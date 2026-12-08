def somar(a, b):
    return a + b

def test_somar():
    assert somar(2, 3) == 5

def test_somar_negativo():
    assert somar(-1, 1) == 0

def test_ver(tmp_path):
    print(tmp_path)
    assert True