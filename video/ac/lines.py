TAIL = 2.6
L = [
 ("H", "Babe, can you turn the AC down? It's freezing!", dict(pre=0.6, say="Babe, can you turn the A C down? It's freezing!", hl={"AC": "y", "FREEZING!": "b"})),  # 0
 ("G", "It's perfect.", dict(hl={"PERFECT.": "y"}, pause=0.5)),                                                    # 1
 ("H", "I'm literally shivering!", dict(gain=1.1, hl={"SHIVERING!": "b"})),                              # 2
 ("G", "Maybe you're just cold-hearted.", dict(hl={"COLD-HEARTED.": "b"}, pause=0.6)),                              # 3
 ("H", "Daniel!", dict(gain=1.25, hl={"DANIEL!": "b"}, pause=1.6)),                                     # 4 -> grabs remote, raises
 ("G", "Why is it so hot in here?!", dict(gain=1.15, hl={"HOT": "b"})),                                  # 5
 ("H", "Because someone changed the temperature.", dict(fx="sweet", hl={"CHANGED": "y", "TEMPERATURE.": "y"}, pause=0.4)),  # 6
 ("G", "It's a refrigerator in here one minute and a desert the next!", dict(hl={"REFRIGERATOR": "y", "DESERT": "b"}, pause=1.2)),  # 7 -> lowers
 ("H", "DON'T TOUCH THAT!", dict(say="Don't touch that!", gain=1.3, hl={"DON'T": "b", "TOUCH": "b", "THAT!": "b"})),  # 8
 ("G", "Give me the remote!", dict(gain=1.15, hl={"REMOTE!": "b"})),                                    # 9
 ("H", "No! I'm comfortable now!", dict(gain=1.1, hl={"COMFORTABLE": "y"})),                            # 10
 ("G", "You're wearing a sweater!", dict(gain=1.1, hl={"SWEATER!": "b"})),                               # 11
 ("H", "And you're wearing shorts!", dict(gain=1.1, hl={"SHORTS!": "b"})),                              # 12
 ("G", "Exactly! My legs are suffering!", dict(gain=1.15, hl={"LEGS": "y", "SUFFERING!": "b"}, pause=1.6)),  # 13 -> AC off
 ("H", "Did you turn it off?", dict(hl={"OFF?": "y"})),                                                 # 14
 ("G", "No.", dict(hl={"NO.": "b"}, pause=0.4)),                                                                   # 15
 ("H", "Then who did?", dict(hl={"WHO": "b"}, pause=0.6)),                                              # 16 -> checks remote
 ("G", "The batteries are dead.", dict(sp=0.92, hl={"BATTERIES": "y", "DEAD.": "b"}, pause=1.6)),       # 17 -> sweating
 ("H", "Well, at least we agree on something.", dict(hl={"AGREE": "y"})),                               # 18
 ("G", "What's that?", dict(hl={"WHAT'S": "y"}, pause=0.3)),                                                       # 19
 ("H", "We need new batteries.", dict(hl={"NEW": "y", "BATTERIES.": "y"}, pause=0.5)),                  # 20
 ("G", "Finally. A relationship decision we can make together.", dict(hl={"RELATIONSHIP": "y", "TOGETHER.": "b"})),  # 21
]
