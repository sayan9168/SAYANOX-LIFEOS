"""Same-split sparse model competition and paired statistical evaluation."""
from __future__ import annotations

import numpy as np

from lifeos.discovery import polynomial_library, sparse_fit
from lifeos.research import dataset_fingerprint


def compete_models(data, target, *, candidates=((1, 0.0), (2, 0.01), (2, 0.05)),
                   test_fraction=0.2, seed=0):
    """Compare sparse polynomial candidates on one deterministic untouched holdout.

    Candidate tuples contain ``(degree, threshold)``. No candidate sees holdout rows
    during fitting; metrics are calculated over exactly the same test indices.
    """
    x, y = np.asarray(data, float), np.asarray(target, float)
    fingerprint = dataset_fingerprint(x, y)
    if y.size < 5 or not 0 < test_fraction < .5 or seed < 0 or not candidates:
        raise ValueError("need >=5 rows, test_fraction in (0,.5), seed >=0 and candidates")
    rng = np.random.default_rng(seed)
    indices = rng.permutation(y.size)
    n_test = max(1, min(y.size-2, int(np.ceil(y.size*test_fraction))))
    train, test = indices[n_test:], indices[:n_test]
    scores=[]
    for item in candidates:
        if len(item) != 2:
            raise ValueError("each candidate must be (degree, threshold)")
        degree, threshold = item
        if not isinstance(degree, (int, np.integer)) or degree < 1 or degree > 5 or not np.isfinite(threshold) or threshold < 0:
            raise ValueError("candidate degree must be 1..5 and threshold finite non-negative")
        fit=sparse_fit(x[train],y[train],int(degree),float(threshold))
        terms={term["term"]:term["coefficient"] for term in fit["terms"]}
        design,names=polynomial_library(x[test],int(degree))
        pred=design @ np.asarray([terms.get(name,0.0) for name in names])
        residual=y[test]-pred
        rss=float(residual @ residual); n=test.size; k=len(terms)
        variance=float(np.sum((y[test]-y[test].mean())**2))
        scores.append({"configuration":{"degree":int(degree),"threshold":float(threshold)},
            "terms":fit["terms"],"complexity":k,"rmse":float(np.sqrt(rss/n)),
            "mae":float(np.mean(np.abs(residual))),"r2":1-rss/variance if variance else None,
            "aic":float(n*np.log(max(rss/n,np.finfo(float).tiny))+2*k),
            "bic":float(n*np.log(max(rss/n,np.finfo(float).tiny))+k*np.log(n)),
            "n_test":int(n)})
    return {"report":"lifeos-model-competition-v1","dataset_sha256":fingerprint,
        "seed":int(seed),"split":{"train_indices":train.tolist(),"test_indices":test.tolist(),
        "n_train":int(train.size),"n_test":int(test.size)},"candidates":scores,
        "selected_candidate_index":int(min(range(len(scores)),key=lambda i:(scores[i]["rmse"],scores[i]["complexity"]))),
        "selection":"minimum held-out RMSE, complexity tie-breaker",
        "warning":"Holdout reuse for candidate selection makes its selected score optimistic; use nested validation for confirmatory estimates."}


def paired_permutation_test(first, second, *, n_permutations=10000, seed=0):
    """Two-sided paired sign-flip randomization test with paired effect size.

    Input values are paired per independent unit (e.g., subjects or trajectories),
    not arbitrary time points. No p-value is returned for fewer than two pairs.
    """
    a,b=np.asarray(first,float),np.asarray(second,float)
    if a.ndim!=1 or b.shape!=a.shape or a.size<2 or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("paired samples must be equal-length finite vectors of size >=2")
    if n_permutations<100 or seed<0:
        raise ValueError("n_permutations >=100 and seed >=0 required")
    d=b-a; observed=float(d.mean()); rng=np.random.default_rng(seed)
    null=np.empty(n_permutations)
    for start in range(0,n_permutations,2048):
        size=min(2048,n_permutations-start)
        signs=rng.choice(np.array([-1.,1.]),size=(size,d.size))
        null[start:start+size]=(signs*d).mean(axis=1)
    p=float((1+np.count_nonzero(np.abs(null)>=abs(observed)))/(n_permutations+1))
    sd=float(d.std(ddof=1)); effect=observed/sd if sd else None
    return {"test":"paired sign-flip permutation, two-sided","mean_difference_second_minus_first":observed,
        "p_value":p,"effect_size_paired_standardized_mean_difference":effect,
        "n_pairs":int(d.size),"n_permutations":n_permutations,"seed":seed,
        "warning":"Validity requires independent paired units and exchangeable sign flips under the null; this is not a causal conclusion."}
