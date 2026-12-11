from dataclasses import dataclass
import sys
import json
import argparse
import pathlib

ERROR_MSG = """usage: ft_turing [-h] jsonfile input

positional arguments:
    jsonfile    json description of the machine

    input   input of the machine

optional arguments:
    -h, --help  show this help message and exit
"""

movements = {
    'RIGHT': 1,
    'LEFT': -1
}

#----------CLASSES--------------------

@dataclass(frozen=True)
class RESULT:
    tape: list | None
    state: str | None
    position: int | None
    valid: bool

@dataclass(frozen=True)
class ACTION :
    state : str | None
    symbol : str | None
    new_state : str | None
    write: str | None
    movement: int | None
    movement_str: str | None

    def show(self):
        print("("+self.state+", "+self.symbol+") -> (" + self.new_state+", "+self.write+", "+self.movement_str+")")

@dataclass(frozen=True)
class DATA :
    name: str | None
    position : int | None
    curr_state: str | None
    blank: str | None
    transitions: dict | None
    finals: dict | None
    states: dict | None
    alphabet : dict | None
    validate: bool | True

    def show(self):
        print("==========================")
        print("         ",self.name)
        print("==========================")
        print(f"Alphabet:    {self.alphabet}")
        print(f"States:      {self.states}")
        print(f"State:        {self.curr_state}")
        print(f"Finals:      {self.finals}")
        print(f"Transitions:")
        for t in self.transitions:
            t.show()
        print("==========================")

#-----------------------show-----------------------------    

def show_tape(tape, position):
    print("[",end="")
    for x in range(len(tape)):
        if x == position:
            print("\033[31m<\033[0m"+tape[x]+"\033[31m>\033[0m",end="")
        else:
            print(tape[x],end="")
    print("]" ,end="")

def show_help():
    print("usage: ft_turing [-h] jsonfile input")
    print("positional arguments:")
    print("jsonfile     json description of the machine")
    print("input        input of the machine\n")
    print("optional arguments:")
    print("-h, --help show this help message and exit")


def show_step(result,operation):
    show_tape(result.tape, result.position)
    print( "      ", end="")
    operation.show()
    return

def show_blocked_step(result):
    print("Error detected: Machine Blocked in this step: ", end="")
    show_tape(result.tape, result.position)
    print("") # this print a \n

#----------------Validators----------------------

def check_Value(values):
    for value in values:
        if value is None:
            raise ValueError("Error : input file data")

def check_value_in_dict(value, dictionary, value_name, dictionary_name):
    if value == "":
        raise ValueError(f"Error : {value_name} value is None")
    elif value not in dictionary:
        raise ValueError(f"Error : {value_name} not in {dictionary_name}")

def check_data (data):
    if data.alphabet is None or data.alphabet == "" or len(data.alphabet) == 0:
        raise ValueError("Error : data.alphabet is None or empty")
    elif data.states is None or data.states == "" or len(data.states) == 0:
        raise ValueError("Error : data.states is None or empty")
    elif len(data.finals) == 0:
            raise ValueError("Error : data.finals are empty")
    elif len(data.transitions) == 0:
            raise ValueError("Error : data.transitions are empty")
    
    check_value_in_dict(data.blank, data.alphabet, "data.blank", "data.alphabet")
    check_value_in_dict(data.curr_state, data.states, "data.initial", "data.states")

    for final in data.finals:
        check_value_in_dict(final, data.states, "data.finals", "data.states")

def check_transitions(transition: dict, states: dict, alphabet: dict):
    check_value_in_dict(transition.state, states, "transition", "data.states")
    check_value_in_dict(transition.new_state, states, "transition.to_state", "data.states")
    check_value_in_dict(transition.symbol, alphabet, "transition.read", "data.alphabet")
    check_value_in_dict(transition.write, alphabet, "transition.write", "data.alphabet")
    
    if transition.movement_str != "RIGHT" and transition.movement_str != "LEFT":
        raise ValueError("Error : transition.action not is RIGHT OR LEFT")

def check_tape(tape, alphabet):
    if tape[-4:] == [".", "t", "x", "t"]: #if tape is a file .txt dont check
        return
    elif len(tape) == 0:
        raise ValueError("Error : the tape is empty")
    for char in tape:
        check_value_in_dict(char, alphabet, "a tape character", "data.alphabet")

def validate_inputs(tape, data) -> bool:
    if tape is None or data is None:
        return False
    try:
        check_Value([data,data.name,data.curr_state,data.blank,data.transitions,
                     data.finals,data.states,data.alphabet])
        if data.validate is True:
            check_data(data)
            check_tape(tape, data.alphabet)
        for transition in data.transitions:
            check_Value([transition.state,transition.symbol,transition.new_state,
                         transition.write,transition.movement])
            if data.validate is True:
                check_transitions(transition, data.states, data.alphabet)
    except ValueError as error:
        print(error)
        return False
    return True

#--------------------------------------

def find_action(actions, state, symbol):
    return next((a for a in actions if a.state == state and a.symbol == symbol), None )

def set_tape(tape, new_symbol, position):
    new_tape = tape.copy()
    new_tape[position] = new_symbol
    return new_tape

def set_position(position , movement):
    return position + movement

# δ(q⁰,a)=(q¹,b,D)
# (State,simbol read) = (new state, symbol wrote, Movement)
def new_action(operation ,result):
    
    if operation is None:
        return RESULT(tape=result.tape,state=result.state,position=result.position,valid=False)
   
    return RESULT(
        tape=set_tape(result.tape, operation.write, result.position),
        state=operation.new_state,
        position=set_position(result.position, operation.movement),
        valid=True)
        
    

def parse_transitions(transitions):
    actions = []

    for state, transitions_list in transitions.items():
        for t in transitions_list:
            actions.append(ACTION(
                state=state,
                symbol=t.get("read"),
                new_state=t.get("to_state"),
                write=t.get("write"),
                movement_str=t.get("action"),
                #if transition.action is not right or left we force "right" and will catch the error in check_transitions()
                movement=movements[t.get("action") if t.get("action") == "RIGHT"
                                    or t.get("action") == "LEFT" else "RIGHT"]
                #movement=movements[t.get("action")]
            ))

    return actions

def get_filedata(path):
    try:
        with open(path, "r") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        print("Error opening "+path+" : "+str(error))
        return None

def process_tape(path, new_tape):
    return build_data(get_filedata(path), new_tape)

def build_data(file_data, new_tape):
    if file_data is None:
        return None, None
    
    return list(new_tape), DATA(name= file_data.get("name"),
                                position= 0, 
                                curr_state= file_data.get("initial"),
                                blank = file_data.get("blank"), 
                                transitions=  parse_transitions(file_data.get("transitions")),
                                finals= file_data.get("finals"),
                                states= file_data["states"],
                                alphabet = file_data.get("alphabet"),
                                validate = False if file_data.get("validate_json") == "False" or file_data.get("validate_json") == "false" else True ),

def process_arguments(argv):
    parser = argparse.ArgumentParser(prog="ft_turing",description="",usage="ft_turing [-h] jsonfile input")
    parser.add_argument("jsonfile",help="json description of the machine")
    parser.add_argument("input",help="input of the machine")
    return parser.parse_args(argv)

def check_tape_boundraries(result,blank):
    if result.position >= len(result.tape):
        return RESULT(tape = result.tape + [blank],
                    state=result.state,
                    position=result.position,
                    valid=result.valid)
    if result.position < 0:
        return RESULT(tape = [blank] + result.tape,
                    state=result.state,
                    position=0,
                    valid=result.valid)
    return result

def main(argv=None):
    if len(argv) != 2:
        print(ERROR_MSG)
        return 1

    args = process_arguments(argv)
    tape, data = process_tape(args.jsonfile, args.input)

    if data is None or validate_inputs(tape, data) is False or len(tape) == 0 :
        return 1
    
    data.show()
    
    result = RESULT(tape=tape,state=data.curr_state,position=data.position,valid=True)
    while result.state not in data.finals and result.valid is True :

        operation = find_action(data.transitions,result.state,result.tape[result.position])
        result = new_action(operation ,result)
        if not result.valid:
            show_blocked_step(result)
            break
        result = check_tape_boundraries(result, data.blank)
        show_step(result,operation)
    
    #print("TAPE STOPPED")

    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))