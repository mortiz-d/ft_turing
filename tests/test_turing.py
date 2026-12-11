from main import process_tape, validate_inputs, main
import pytest
from pathlib import Path
import io
from contextlib import redirect_stdout

O_SEL = "\033[31m<\033[0m"
C_SEL = "\033[31m>\033[0m"

##  TESTER JSON_ERRORS  ##

JSON_DIR = Path(__file__).resolve().parent / "machines" / "wrong" / "json"

JSON_FILES = [
    ("wrong_json_1.json", None),
    ("wrong_json_2.json", None),
    ("wrong_json_3.json", None),
    ("wrong_json_4.json", None),
    ("wrong_json_5.json", None),
]

@pytest.mark.parametrize("filename, expected", JSON_FILES)
def test_json_validator(filename, expected):
    tape, data = process_tape(str(JSON_DIR / filename), "11+11=")
    assert data is expected


##  TESTER DATA_ERRORS  ##

DATA_DIR = Path(__file__).resolve().parent / "machines" / "wrong" / "data"

DATA_FILES = [
    ("wrong_data_1.json", False),
    ("wrong_data_2.json", False),
    ("wrong_data_3.json", False),
    ("wrong_data_4.json", False),
    ("wrong_data_5.json", False),
    ("wrong_data_6.json", False)
]

@pytest.mark.parametrize("filename, expected", DATA_FILES)
def test_data_validator(filename, expected):
    tape, data = process_tape(str(DATA_DIR / filename), "11+11=")
    assert validate_inputs(tape, data) is expected


##  TESTER TRANSITION_ERRORS  ##

TRANSITION_DIR = Path(__file__).resolve().parent / "machines" / "wrong" / "transition"

TRANSITION_FILES = [
    ("wrong_transition_1.json", False),
    ("wrong_transition_2.json", True),
    ("wrong_transition_3.json", False),
    ("wrong_transition_4.json", False),
    ("wrong_transition_5.json", False),
    ("wrong_transition_6.json", False),
    ("wrong_transition_7.json", False),
]

@pytest.mark.parametrize("filename, expected", TRANSITION_FILES)
def test_transition_validator(filename, expected):
    tape, data = process_tape(str(TRANSITION_DIR / filename), "11+11=")
    assert validate_inputs(tape, data) is expected

##  TESTER INPUTS_ERRORS  ##

SUBTRACTION_FILE = "./machines/subtraction/subtraction.json"

WRONG_INPUTS = [
    ("a-1=", False),
    ("1-1=", True),
    ("1-t1=", False),
    ("", False),
    ("1", True),
    ("1--1=", True)
]

@pytest.mark.parametrize("input, expected", WRONG_INPUTS)
def test_inputs_validator(input, expected):
    tape, data = process_tape(str(SUBTRACTION_FILE), input)
    assert validate_inputs(tape, data) is expected

##  TESTER BLOCKED  ##

SUBTRACTION_FILE = "./machines/subtraction/subtraction.json"

SUBTRACTION_INPUTS = [
    ("11--11=", False),
    ("11.=", False),
    ("=11-1.=", False),

]

@pytest.mark.parametrize("input, expected", SUBTRACTION_INPUTS)
def test_blocked_machine(input, expected):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        assert main([SUBTRACTION_FILE, input]) == expected
    
    buffer = buffer.getvalue().splitlines()
    for line in buffer:
        result = line
    print("Program input:    [" + input + "]")
    print("program output:  ", result)

##  TESTER MAIN  ##

def get_last_line(buffer) -> str:
    buffer = buffer.splitlines()
    for line in buffer:
        last_line = line
    return last_line[last_line.find("[", 0) : last_line.find("]", 0) + 1]


SUBTRACTION_FILE = "./machines/subtraction/subtraction.json"

SUBTRACTION_INPUTS = [
    ("11-11=", "[."+O_SEL+"."+C_SEL+"....]"),
    ("111-11=", "[1."+O_SEL+"."+C_SEL+"....]"),
    ("11-11=", "[."+O_SEL+"."+C_SEL+"....]"),
    ("11111-1=", "[1111"+O_SEL+"."+C_SEL+"...]"),
]

@pytest.mark.parametrize("input, expected", SUBTRACTION_INPUTS)
def test_subtraction(input, expected):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        assert main([SUBTRACTION_FILE, input]) == 0
    
    result = get_last_line(buffer.getvalue())
    print("Program input:    [" + input + "]")
    print("program output:  ", result)
    print("expected output: ", expected)
    assert result == expected

##  TESTER UNARY_ADDTITIONS  ##

ADDITION_FILE = "./machines/additions/unary.json"

ADDITION_INPUTS = [
    ("11+11=", "[1111."+O_SEL+"."+C_SEL+"]"),
    ("1+1=", "[11."+O_SEL+"."+C_SEL+"]"),
    ("111+11=", "[11111."+O_SEL+"."+C_SEL+"]"),
    ("1+11111=", "[111111."+O_SEL+"."+C_SEL+"]"),
    ("11111111111111111111111111111111111111111111111111111111111111111+1=", "[111111111111111111111111111111111111111111111111111111111111111111."+O_SEL+"."+C_SEL+"]"),
    ("11111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111+111111111111111111111111111111111111111111111111111111111111111111111111111111=", "[11111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111."+O_SEL+"."+C_SEL+"]"),
]

@pytest.mark.parametrize("input, expected", ADDITION_INPUTS)
def test_unary_additions(input, expected):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        assert main([ADDITION_FILE, input]) == 0
    
    result = get_last_line(buffer.getvalue())
    print("Program input:    [" + input + "]")
    print("program output:  ", result)
    print("expected output: ", expected)
    assert result == expected


##  TESTER PALINDROME  ##

PALINDROME_FILE = "./machines/palindrome/unary.json"

PALINDROME_INPUTS = [
    ("0100", "[XY0Xn"+O_SEL+"."+C_SEL+"]"),
    ("0110", "[XYYXy"+O_SEL+"."+C_SEL+"]"),
    ("01010", "[XYXYXy"+O_SEL+"."+C_SEL+"]"),
    ("01101", "[X1100n"+O_SEL+"."+C_SEL+"]"),
    ("0101010101010101010", "[XYXYXYXYXYXYXYXYXYXy"+O_SEL+"."+C_SEL+"]"),
    ("000000000000000000000000000000", "[XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXy"+O_SEL+"."+C_SEL+"]"),
    ("000000000000000000000000000000010000000000000000000000000", "[XXXXXXXXXXXXXXXXXXXXXXXXXX000000XXXXXXXXXXXXXXXXXXXXXXXXXn"+O_SEL+"."+C_SEL+"]"),
]

@pytest.mark.parametrize("input, expected", PALINDROME_INPUTS)
def test_palindrome(input, expected):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        assert main([PALINDROME_FILE, input]) == 0
    
    result = get_last_line(buffer.getvalue())
    print("Program input:    [" + input + "]")
    print("program output:  ", result)
    print("expected output: ", expected)
    assert result == expected

##  TESTER LANGUAGE0N1N  ##

LANGUAGE0N1N_FILE = "./machines/language0n1n/unary.json"

LANGUAGE0N1N_INPUTS = [
    ("01", "[XYy"+O_SEL+"."+C_SEL+"]"),
    ("011", "[XY1n"+O_SEL+"."+C_SEL+"]"),
    ("0011", "[XXYYy"+O_SEL+"."+C_SEL+"]"),
    ("00001111", "[XXXXYYYYy"+O_SEL+"."+C_SEL+"]"),
    ("10", "[10n"+O_SEL+"."+C_SEL+"]"),
    ("0110", "[XY10n"+O_SEL+"."+C_SEL+"]"),
    ("0000000000000000000011111111111111111111", "[XXXXXXXXXXXXXXXXXXXXYYYYYYYYYYYYYYYYYYYYy"+O_SEL+"."+C_SEL+"]"),
    ("000000000000000000000000000000000000000000000000000000000000111111111111111111111111111111111111111111111111111111111111", "[XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYy"+O_SEL+"."+C_SEL+"]"),
    ("0000000000000000000000000000000000000000000000000000000000001111111111111111111111111111111111111111111111111111111111111", "[XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYY1n"+O_SEL+"."+C_SEL+"]"),
]

@pytest.mark.parametrize("input, expected", LANGUAGE0N1N_INPUTS)
def test_language0n1n(input, expected):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        assert main([LANGUAGE0N1N_FILE, input]) == 0
    
    result = get_last_line(buffer.getvalue())
    print("Program input:    [" + input + "]")
    print("program output:  ", result)
    print("expected output: ", expected)
    assert result == expected


##  TESTER LANGUAGE02N  ##

LANGUAGE02N_FILE = "./machines/language02n/unary.json"

LANGUAGE02N_INPUTS = [
    ("00", "[00y"+O_SEL+"."+C_SEL+"]"),
    ("000000", "[000000y"+O_SEL+"."+C_SEL+"]"),
    ("0000000", "[0000000n"+O_SEL+"."+C_SEL+"]"),
    ("000000000000000000000000", "[000000000000000000000000y"+O_SEL+"."+C_SEL+"]"),
    ("00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000", "[00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000n"+O_SEL+"."+C_SEL+"]"),
    ("000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000", "[000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000y"+O_SEL+"."+C_SEL+"]"),
]

@pytest.mark.parametrize("input, expected", LANGUAGE02N_INPUTS)
def test_language02n(input, expected):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        assert main([LANGUAGE02N_FILE, input]) == 0
    
    result = get_last_line(buffer.getvalue())
    print("Program input:    [" + input + "]")
    print("Program output:  ", result)
    print("Expected output: ", expected)
    assert result == expected

##  TESTER UTM  ##

UTM_FILE = "machines/utm/unary.json"

UTM_INPUTS = [
    ("<q00>%q00,0¬y?q00¿R|X001100........", False),
    ("<q00>%q00,0¬y?q01¿R#q01,0¬n?q00¿R|X000000........", False),
    ("<q00>%q00,.¬.?q11¿R#q00,1¬1?q00¿R#q00,n¬1?q01¿R#q00,y¬.?q11¿R#q01,.¬.?q11¿R#q01,1¬1?q01¿R#q01,n¬n?q11¿R#q01,y¬.?q10¿L#q10,1¬.?q11¿R|X111n11y........", False),
    ("<q000>%q000,.¬y?q100¿R#q000,1¬1?q011¿R#q000,0¬z?q001¿R#q000,z¬z?q000¿R#q000,w¬w?q000¿R#q001,.¬.?q011¿L#q001,1¬w?q010¿L#q001,0¬0?q001¿R#q001,z¬z?q100¿R#q001,w¬w?q001¿R#q010,.¬.?q100¿R#q010,1¬w?q100¿L#q010,0¬0?q010¿L#q010,z¬z?q000¿R#q010,w¬w?q010¿L#q011,.¬n?q100¿R#q011,1¬1?q011¿R#q011,0¬0?q011¿R#q011,z¬z?q011¿R#q011,w¬w?q011¿R|X000111", False),
]

@pytest.mark.parametrize("input, expected", UTM_INPUTS)
def test_utm(input, expected):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        assert main([UTM_FILE, input]) == expected
    
    buffer = buffer.getvalue().splitlines()
    for line in buffer:
        result = line
    print("Program input:    [" + input + "]")
    print("Program output:  ", result)