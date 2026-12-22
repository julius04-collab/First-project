TAIL = 2.0
L = [
 ("H", "You said you would wash the dishes yesterday.", dict(pre=0.5, hl={"DISHES": "y", "YESTERDAY.": "b"}, sp=1.02)),   # 0
 ("G", "I never said yesterday. I said I'd do them soon.", dict(hl={"SOON.": "y"})),                                     # 1
 ("H", "Daniel, that was three days ago!", dict(gain=1.15, hl={"THREE": "b", "DAYS": "b"})),                             # 2
 ("G", "Exactly. Three days is still soon.", dict(hl={"STILL": "y", "SOON.": "y"}, pause=0.3)),                          # 3
 ("H", "That's not how soon works!", dict(gain=1.15, hl={"SOON": "b"})),                                                  # 4
 ("G", "Let's not make assumptions.", dict(hl={"ASSUMPTIONS.": "y"}, pause=0.6)),                                         # 5
 ("G", "You know what? Let's ask Google.", dict(hl={"GOOGLE.": "b"}, gain=1.1)),                                          # 6
 ("H", "Ask Google what?", dict(hl={"WHAT?": "y"})),                                                                      # 7
 ("G", "The meaning of soon.", dict(hl={"SOON.": "y"}, pause=1.2)),                                                       # 8 typing
 ("G", "See? It says, in a short time.", dict(cap="See? It says \"in a short time.\"", hl={"SHORT": "y", "TIME.": "y"})), # 9
 ("H", "And how long is a short time?", dict(hl={"HOW": "y", "LONG": "y"})),                                              # 10
 ("G", "That's exactly what we're investigating.", dict(hl={"INVESTIGATING.": "b"}, pause=0.4)),                          # 11
 ("G", "Is three days considered soon?", dict(hl={"THREE": "y", "DAYS": "y", "SOON?": "y"}, pause=1.6)),                  # 12 reads, locks phone
 ("H", "What did it say?", dict(hl={"SAY?": "y"})),                                                                       # 13
 ("G", "Nothing important.", dict(hl={"NOTHING": "y"}, sp=0.98)),                                                         # 14
 ("H", "Daniel!", dict(gain=1.25, hl={"DANIEL!": "b"})),                                                                  # 15
 ("G", "It says it depends on the context.", dict(hl={"CONTEXT.": "y"})),                                                 # 16
 ("H", "What context?", dict(hl={"CONTEXT?": "y"})),                                                                      # 17
 ("G", "The context of me not wanting to wash those dishes.", dict(hl={"NOT": "b", "WANTING": "b", "DISHES.": "y"}, pause=1.1)),  # 18 folds arms
 ("H", "Search this. How to deal with a lazy boyfriend.", dict(cap="Search this: \"How to deal with a lazy boyfriend.\"", hl={"LAZY": "b", "BOYFRIEND.": "y"})),  # 19
 ("G", "Fine!", dict(hl={"FINE!": "y"}, pause=1.0)),                                                                      # 20 typing
 ("G", "It says communication is important.", dict(hl={"COMMUNICATION": "y"})),                                           # 21
 ("H", "Exactly.", dict(hl={"EXACTLY.": "y"}, pause=0.3)),                                                                # 22
 ("G", "And it also says sharing household responsibilities is healthy.", dict(hl={"HOUSEHOLD": "y", "RESPONSIBILITIES": "y"}, pause=0.8)),  # 23 she smiles
 ("G", "Google is clearly biased.", dict(hl={"BIASED.": "b"}, pause=0.9)),                                                # 24 sponge
 ("H", "Go argue with the dishes.", dict(hl={"ARGUE": "y", "DISHES.": "b"}, pause=1.1)),                                  # 25
 ("G", "I'm switching to Bing.", dict(hl={"BING.": "b"}, sp=0.98, pause=0.2)),                                            # 26
]
