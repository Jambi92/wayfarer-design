"""L2 norms of ALL sampled violations and their analytic Jacobian.

Zero residual is equivalent to every retained sampled inequality passing.
This gives the optimizer gradients from every violating frame, instead of
switching between individual worst frames. No acceptance threshold is relaxed.
"""
import numpy as np


def jacobian(x, model):
    m = model
    points = m['coordinates'](x)
    n, area = m['normals'](points)
    raw = n * (area[..., None] + 1e-12)
    blocks = m['constraint_blocks'](x)
    support_indices = m['si']
    ns, nk = len(m['support']), len(m['centres'])
    result = []; residuals=[]; margin=1e-6

    def unit_pullback(frame, quad, gradient):
        length = area[frame, quad]
        normal = raw[frame, quad]
        den = length + 1e-12
        return gradient / den[:, None] - normal * (
            (gradient * normal).sum(1) /
            (np.maximum(length, 1e-20) * den * den)
        )[:, None]

    for block_id, block in enumerate(blocks[:5]):
        negative=np.minimum(block-margin,0)
        norm=np.linalg.norm(negative,axis=0)
        residuals.append(norm)
        frame,element=np.nonzero(negative<0)
        if not len(frame):
            result.append(np.zeros((block.shape[1],nk*ns*3)))
            continue
        row = np.arange(len(element))
        gradient = np.zeros((len(element), len(m['ids']), 3))

        def scatter_quad(quad, raw_gradient):
            q = m['Q'][quad]
            u = points[frame, q[:, 2]] - points[frame, q[:, 0]]
            v = points[frame, q[:, 3]] - points[frame, q[:, 1]]
            gu = np.cross(v, raw_gradient)
            gv = np.cross(raw_gradient, u)
            for column, value in ((0, -gu), (2, gu), (1, -gv), (3, gv)):
                np.add.at(gradient, (row, q[:, column]), value)

        if block_id in (0, 1):
            a, b = m['pairs'][element].T
            sign = 1.0 if block_id == 0 else -1.0
            scatter_quad(a, unit_pullback(frame, a, sign * n[frame, b]))
            scatter_quad(b, unit_pullback(frame, b, sign * n[frame, a]))
        elif block_id == 2:
            scatter_quad(element, unit_pullback(frame, element, m['refs'][frame, element]))
        elif block_id == 3:
            g = raw[frame, element] / np.maximum(area[frame, element], 1e-20)[:, None]
            g /= (m['a0'][frame, element] + 1e-20)[:, None]
            scatter_quad(element, g)
        else:
            e = m['edges'][element]
            delta = points[frame, e[:, 1]] - points[frame, e[:, 0]]
            direction = delta / np.maximum(np.linalg.norm(delta, axis=1), 1e-20)[:, None]
            np.add.at(gradient, (row, e[:, 0]), direction)
            np.add.at(gradient, (row, e[:, 1]), -direction)
        rest_gradient = np.einsum('rvi,rvij->rvj', gradient[:, support_indices],
                                  m['matrix'][frame][:, support_indices])
        ungrouped=np.concatenate([
            (rest_gradient * m['weight'][frame, key, None, None]).reshape(len(element), -1)
            for key in range(nk)
        ], axis=1)
        grouped=np.zeros((block.shape[1],nk*ns*3))
        factor=negative[frame,element]/norm[element]
        np.add.at(grouped,element,ungrouped*factor[:,None])
        result.append(grouped)

    if m['motion_enabled']:
        field = m['fields'](x)
        shift = np.einsum('fk,kvi->fvi', m['mw'], field)
        relative = np.einsum('fvij,fvj->fvi', m['mm'], shift)
        motion = m['old_motion'] + relative[m['pair'][:, 1]] - relative[m['pair'][:, 0]]
        negative=np.minimum(blocks[5]-margin,0)
        norm=np.linalg.norm(negative,axis=0)
        residuals.append(norm)
        active,vertex=np.nonzero(negative<0)
        a, b = m['pair'][active].T
        delta = motion[active, vertex]
        unit = delta / np.maximum(np.linalg.norm(delta, axis=1), 1e-20)[:, None]
        block_jacobian = np.zeros((len(active), nk * ns * 3))
        row=np.arange(len(active))
        for key in range(nk):
            transform = (m['mm'][b, vertex] * m['mw'][b, key, None, None]
                         - m['mm'][a, vertex] * m['mw'][a, key, None, None])
            g = -np.einsum('ri,rij->rj', unit, transform)
            for component in range(3):
                block_jacobian[row, key * ns * 3 + vertex * 3 + component] = g[:, component]
        grouped=np.zeros((ns,nk*ns*3))
        factor=negative[active,vertex]/norm[vertex]
        np.add.at(grouped,vertex,block_jacobian*factor[:,None])
        result.append(grouped)

    joined = np.concatenate(result, axis=0)
    assert np.isfinite(joined).all()
    return np.concatenate(residuals),joined
