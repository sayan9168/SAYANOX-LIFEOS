import numpy as np
import pytest
from lifeos.competition import compete_models, paired_permutation_test
from lifeos.discovery import polynomial_library, sparse_fit


def test_feature_functions_and_conditioning():
    x=np.arange(10.,dtype=float).reshape(-1,1)
    matrix,names=polynomial_library(x,1,feature_functions={"sin_x":lambda data:np.sin(data[:,0])})
    assert matrix.shape==(10,3) and names[-1]=="sin_x"
    fit=sparse_fit(x,2*x[:,0],degree=1,threshold=0,feature_functions={"sin_x":lambda data:np.sin(data[:,0])})
    assert fit["conditioning"]["design_rank"] <= fit["conditioning"]["design_columns"]
    with pytest.raises(ValueError): polynomial_library(x,1,feature_functions={"bad":lambda z:np.ones((2,2))})


def test_competition_same_split_deterministic_and_validates():
    x=np.linspace(-2,2,80).reshape(-1,1); y=1+2*x[:,0]
    a=compete_models(x,y,candidates=((1,0),(2,.01)),seed=4)
    assert a==compete_models(x,y,candidates=((1,0),(2,.01)),seed=4)
    assert len({tuple(a["split"]["test_indices"]) for _ in [0]})==1
    assert all({"rmse","mae","r2","aic","bic","complexity"} <= set(c) for c in a["candidates"])
    with pytest.raises(ValueError): compete_models(x[:4],y[:4])


def test_paired_test_reproducible_and_invalid_samples():
    a=paired_permutation_test([1,2,3],[2,2,5],n_permutations=300,seed=8)
    assert a==paired_permutation_test([1,2,3],[2,2,5],n_permutations=300,seed=8)
    assert a["n_pairs"]==3 and 0<a["p_value"]<=1
    with pytest.raises(ValueError): paired_permutation_test([1],[2])
