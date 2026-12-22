TAIL = 2.4
L = [
 ("H", "Babe, can I have a bite?", dict(pre=1.8, fx="sweet", hl={"BITE?": "y"})),                                # 0
 ("G", "Sure.", dict(pause=1.8, hl={"SURE.": "y"})),                                                              # 1 -> mega bite
 ("G", "That's not a bite. That's an entire chapter!", dict(gain=1.1, hl={"ENTIRE": "b", "CHAPTER!": "b"})),      # 2
 ("H", "What's yours is mine, babe.", dict(fx="sweet", hl={"YOURS": "y", "MINE,": "y"})),                         # 3
 ("G", "Okay... but why is mine disappearing faster?", dict(hl={"DISAPPEARING": "b", "FASTER?": "y"}, pause=0.9)),  # 4 -> opens juice
 ("H", "Can I have some?", dict(fx="sweet", hl={"SOME?": "y"})),                                                  # 5
 ("G", "You have your own drink.", dict(hl={"OWN": "y", "DRINK.": "y"})),                                         # 6
 ("H", "But yours tastes better.", dict(fx="sweet", hl={"BETTER.": "y"})),                                        # 7
 ("G", "It's the exact same drink!", dict(gain=1.15, hl={"EXACT": "b", "SAME": "b"})),                            # 8
 ("H", "Maybe yours has more love in it.", dict(fx="sweet", hl={"LOVE": "y"}, pause=2.0)),                        # 9 -> gulp
 ("G", "I need to start hiding things.", dict(hl={"HIDING": "b"}, sp=1.0, pause=1.6)),                            # 10 -> later
 ("G", "Wait. Is that my hoodie?", dict(hl={"MY": "y", "HOODIE?": "y"})),                                          # 11
 ("H", "Our hoodie.", dict(fx="sweet", hl={"OUR": "b"})),                                                         # 12
 ("G", "You have three hoodies!", dict(hl={"THREE": "y"})),                                                       # 13
 ("H", "And you have three hoodies. So technically, we have six.", dict(hl={"TECHNICALLY,": "y", "SIX.": "b"})),  # 14
 ("G", "That's not how ownership works!", dict(gain=1.1, hl={"OWNERSHIP": "b"})),                                 # 15
 ("H", "It is how relationships work.", dict(fx="sweet", hl={"RELATIONSHIPS": "y"}, pause=0.8)),                  # 16
 ("G", "Fine. Since we're sharing everything, can I have your phone password?", dict(hl={"SHARING": "y", "PASSWORD?": "b"})),  # 17
 ("H", "No.", dict(gain=1.2, hl={"NO.": "b"}, pause=0.5)),                                                        # 18
 ("G", "Why not? What's yours is mine, right?", dict(hl={"YOURS": "y", "MINE,": "y"})),                           # 19
 ("H", "Some things are personal, Daniel.", dict(hl={"PERSONAL,": "y"}, pause=2.2)),                              # 20 -> slow look
 ("G", "So my burger, my drink and my clothes are public property... but your password is classified information?", dict(hl={"PUBLIC": "y", "PROPERTY…": "y", "CLASSIFIED": "b"})),  # 21
 ("H", "Exactly!", dict(fx="sweet", hl={"EXACTLY!": "y"}, pause=0.6)),                                            # 22
 ("G", "I need a new relationship contract.", dict(hl={"CONTRACT.": "b"}, sp=0.98, pause=0.3)),                   # 23
]
