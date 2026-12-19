from src.toy import make_scenario
from src.metrics.tracking_metrics import evaluate

def test_perfect():
    truth, _ = make_scenario("crossing")
    m = evaluate(truth, truth)
    assert m["id_switches"] == 0 and m["wrong_joins"] == 0 and m["completeness"] == 1.0 and m["ids_per_cell"] == 1.0

def test_swap():
    truth, _ = make_scenario("crossing")
    pred = {0: {}, 1: {}}
    for f in range(40):
        a, b = (0, 1) if f < 20 else (1, 0)
        pred[a][f] = truth[0][f]; pred[b][f] = truth[1][f]
    m = evaluate(pred, truth)
    assert m["id_switches"] == 2 and m["wrong_joins"] == 2