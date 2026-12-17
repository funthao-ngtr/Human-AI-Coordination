import numpy as np
from training.behavior_cloning.event_data import event_groups,event_weights

def test_event_groups_previous_physics_tick():
    # At t=2 fire jump is already held since t=1, not onset.
    # At t=4 water begins jumping, while fire releases jump.
    a=np.array([[1,0],[4,0],[4,0],[4,2],[1,5],[1,5],[1,5]],dtype=int)
    np.testing.assert_array_equal(event_groups(a),[[1,0],[0,0],[1,2],[0,0]])
    np.testing.assert_array_equal(event_groups(np.array([[3,0]])),[[2,0]])

def test_event_weights():
    g=np.array([0]*500+[1]*10+[2])
    c=dict(transition_cap=10,jump_onset_cap=40)
    w,counts=event_weights(g,c)
    assert np.all(counts==[500,10,1])
    assert np.isclose(w[1]/w[0],10) and np.isclose(w[2]/w[0],40)
    assert np.isclose(w[g].mean(),1)
    w,counts=event_weights(np.zeros(7,int),c)
    assert np.isclose(w[0],1) and np.isfinite(w).all()
