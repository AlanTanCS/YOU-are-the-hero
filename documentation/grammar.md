```ebnf
story                   = entry_file, { scene_file } ;
entry_file              = { blank_line | entry_statement } ;
scene_file              = { blank_line | scene_statement } ;

entry_statement         = entry_action | comment ;
entry_action            = scene_list | combat_list | global_declaration | "SCENE.", scene_action | "LIST.", list_statement ;
scene_list              = "SCENE_LIST", name_list ;
combat_list             = "COMBAT_LIST", name_list ;
global_declaration      = "GLOBAL", identifier, value ;

scene_statement         = node_declaration | scene_action | comment ;
scene_action            = print_statement | input_statement | set_statement | conditional_statement | goto_statement | cast_statement
                        | for_statement | while_statement | end_statement | "ENTRY.", entry_action | "LIST.", list_statement ;
node_declaration        = "NODE", name ;
print_statement         = "PRINT", value ;
input_statement         = "INPUT", identifier ;
set_statement           = "SET", identifier, value ;
conditional_statement   = "IF", comparison, "THEN", scene_action ;
goto_statement          = "GOTO", ("NODE" | "SCENE" | "COMBAT"), name ;
cast_statement          = "CAST", value, type ;
for_statement           = "FOR", identifier, "FROM", ( integer | identifier | expression ),
                          "TO", ( integer | identifier | expression ) ;
while_statement         = "WHILE", comparison ;
end_statement           = "END" ;


list_statement          = list_get | list_set | list_insert | list_remove | list_length ;
list_index              = integer | identifier | expression ;
list_get                = "GET", ( identifier | list_literal ), list_index ;
list_set                = "SET", ( identifier | list_literal ), list_index, value ;
list_insert             = "INSERT", ( identifier | list_literal ), list_index, value ;
list_remove             = "REMOVE", ( identifier | list_literal ), list_index ;
list_length             = "LENGTH", ( identifier | list_literal ) ;

function                = "LIST.", list_get | "LIST.", list_length | cast_statement ;
expression              = "(", [ comparison_expression ], ")" ;
comparison_expression   = additive_expression, [ comparison_operator, additive_expression ] ;
additive_expression     = mult_expression, { arithmetic_operator, mult_expression } ;
mult_expression         = unary_expression, { multiplication_operator, unary_expression } ;
unary_expression        = "-", unary_expression | value ;
expression_value        = string | integer | identifier | expression | function | boolean ;
value                   = string | integer | identifier | list_literal | expression | unary_expression | boolean ;
comparison              = boolean | expression ;

name_list               = "[", [ name, { ",", name } ], "]" ;
list_literal            = "[", [ value, { ",", value } ], "]" ;

name                    = identifier ;
identifier              = ( letter | under_score ), { letter | digit | under_score } ;
integer                 = [ "-" ], digit, { digit } ;
string                  = '"', { any_character_except_quote_or_newline }, '"' ;
type                    = "INTEGER" | "STRING" ;
boolean                 = "TRUE" | "FALSE" ;

arithmetic_operator     = "+" ;
comparison_operator     = "==" | ">" | "<" ;

comment                 = "//", { any_character }, newline ;
blank_line              = newline ;
```
