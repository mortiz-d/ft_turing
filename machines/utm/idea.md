| Zona | Función | Comportamiento |
|---|---|---|
| < ESTADO | Estado actual | Se actualiza |
| > FIN ESTADO | Estado actual | Se actualiza |
q -> Q
0 -> =
1 -> !
2 -> "
3 -> ·
4 -> $
5 -> %
6 -> &
7 -> /
8 -> (
9 -> )

ALFABETO
0
1
y
n
x
z
.

| #DESCRIPCION | Reglas de transición Inmutable |

%SELECCIONADO,lectura,lectura_tape,Escribir_tape,movimiento
#ESTADO,lectura_tape¬Escribir_tape?NEW_STATE¿movimiento

%q00,0¬1?q00¿R#q00,1¬0?q00¿R

| |CINTA... | Cinta simulada | Crece y cambia |


[
    "COMPARE_START",
    "MARK_CURRENT_Q",
    "MARK_CURRENT_0",
    "MARK_CURRENT_1",
    "FIND_DESCRIPTION_STATE",
    "COMPARE_Q",
    "COMPARE_0",
    "COMPARE_1",
    "RETURN_TO_STATE",
    "CHECK_END",
    "RESTORE_MARKS",
    "MATCH",
    "NO_MATCH"
]