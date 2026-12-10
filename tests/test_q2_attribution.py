import sys, pathlib, numpy as np
import importlib.util
_spec = importlib.util.spec_from_file_location("q2_harness", pathlib.Path(__file__).resolve().parent.parent / "studies/zero-cost-loop/q2-attribution-ground-truth/harness.py")
h = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(h)

def _known_net(bit):
    W1 = np.zeros((h.HID, h.N_BITS)); W1[0, bit] = 1.0; w2 = np.zeros(h.HID); w2[0] = 2.0
    return h.Net(W1, np.zeros(h.HID), w2, 0.0)

def test_hand_built_network_gives_perfect_auroc_for_all_methods():
    net = _known_net(3); y = np.sign(h.X_ALL[:, 3]); A = h.attributions(net, y, 0)
    for m in h.METHODS:
        assert h.auroc(A[m], [3]) == 1.0, m

def test_training_reaches_full_accuracy_on_a_task():
    rel, y = h.make_task("MAJ", 0); net, acc = h.train(y, 0, steps=3000)
    assert acc == 1.0

def test_planted_bug_reversed_scores_is_caught():
    net = _known_net(3); y = np.sign(h.X_ALL[:, 3]); A = h.attributions(net, y, 0)
    assert h.auroc(-A["gxi_abs"], [3]) < 0.5      # a sign bug flips the AUROC below chance, so the check flags it

def test_auroc_of_ties_is_half():
    assert h.auroc(np.zeros(h.N_BITS), [1, 2, 3]) == 0.5
