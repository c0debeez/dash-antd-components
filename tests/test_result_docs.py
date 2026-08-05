from docs.examples.feedback.result import DEMOS


def test_result_examples_do_not_pass_react_key_to_dash_children():
    assert all("key=" not in demo.python_source for demo in DEMOS)
