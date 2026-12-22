TAIL = 2.6
L = [
 ("H", "Babe, let's test your memory.", dict(pre=0.6, fx="sweet", hl={"TEST": "y", "MEMORY.": "y"})),          # 0
 ("G", "Easy. My memory is excellent.", dict(hl={"EXCELLENT.": "y"})),                                          # 1
 ("H", "What's my favourite colour?", dict(say="What's my favorite color?", hl={"COLOUR?": "y"})),             # 2
 ("G", "Pink.", dict(hl={"PINK.": "b"}, pause=0.2)),                                                            # 3
 ("H", "Correct! What's my favourite food?", dict(say="Correct! What's my favorite food?", hl={"CORRECT!": "y", "FOOD?": "y"})),  # 4
 ("G", "Pizza!", dict(gain=1.15, hl={"PIZZA!": "y"})),                                                          # 5
 ("H", "Wrong. It's pasta.", dict(hl={"WRONG.": "b", "PASTA.": "y"})),                                          # 6
 ("G", "Since when?!", dict(gain=1.2, hl={"WHEN?!": "b"})),                                                     # 7
 ("H", "Since always!", dict(gain=1.15, hl={"ALWAYS!": "b"}, pause=0.4)),                                       # 8
 ("H", "What's my birthday?", dict(hl={"BIRTHDAY?": "y"})),                                                     # 9
 ("G", "June...", dict(sp=0.85, hl={"JUNE...": "y"}, pause=0.3)),                                               # 10
 ("H", "June what?", dict(hl={"WHAT?": "b"})),                                                                  # 11
 ("G", "The middle of June.", dict(hl={"MIDDLE": "y"})),                                                        # 12
 ("H", "Daniel!", dict(gain=1.25, hl={"DANIEL!": "b"})),                                                        # 13
 ("G", "Okay, okay. What's the next question?", dict(hl={"NEXT": "y"})),                                        # 14
 ("H", "What's my shoe size?", dict(hl={"SHOE": "y", "SIZE?": "y"})),                                           # 15
 ("G", "Two feet.", dict(hl={"TWO": "b", "FEET.": "b"}, pause=1.3)),                                            # 16 -> stare
 ("G", "My turn! What's my favourite football team?", dict(say="My turn! What's my favorite football team?", hl={"TURN!": "y", "FOOTBALL": "y"})),  # 17
 ("H", "Easy. Manchester United.", dict(hl={"MANCHESTER": "y", "UNITED.": "y"})),                               # 18
 ("G", "Correct!", dict(gain=1.15, hl={"CORRECT!": "y"})),                                                      # 19
 ("H", "What's your favourite game?", dict(say="What's your favorite game?", hl={"GAME?": "y"})),              # 20
 ("G", "You know that one.", dict(hl={"KNOW": "y"})),                                                           # 21
 ("H", "Correct again!", dict(hl={"AGAIN!": "y"})),                                                             # 22
 ("G", "See? You know everything about me!", dict(hl={"EVERYTHING": "y"})),                                     # 23
 ("H", "I live with you. It's hard not to.", dict(hl={"LIVE": "y", "HARD": "b"}, pause=0.7)),                   # 24
 ("H", "One last question. What's my middle name?", dict(hl={"LAST": "y", "MIDDLE": "b", "NAME?": "b"}, pause=1.6)),  # 25 -> freeze
 ("G", "You have a middle name?", dict(sp=0.92, hl={"MIDDLE": "b", "NAME?": "b"}, pause=0.8)),                  # 26 -> stands
 ("G", "Wait! I know! It's... Sophia!", dict(hl={"KNOW!": "y", "SOPHIA!": "b"})),                               # 27
 ("H", "That's your warning.", dict(fx="deep", hl={"WARNING.": "b"})),                                          # 28
 ("G", "My memory is suddenly improving!", dict(gain=1.15, hl={"IMPROVING!": "y"}, pause=0.5)),                 # 29 -> walks
 ("G", "I remember your favourite colour! Your favourite food! Your entire shoe collection!", dict(say="I remember your favorite color! Your favorite food! Your entire shoe collection!", gain=1.15, hl={"COLOUR!": "y", "FOOD!": "y", "SHOE": "y", "COLLECTION!": "y"})),  # 30
 ("H", "What about my middle name?", dict(hl={"MIDDLE": "b", "NAME?": "b"}, pause=0.3)),                        # 31
 ("G", "Let's not get greedy!", dict(gain=1.2, hl={"GREEDY!": "b"})),                                           # 32
]
