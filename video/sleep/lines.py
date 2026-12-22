TAIL = 2.6
L = [
 ("H", "No, Michael... don't leave me.", dict(pre=1.6, fx="sleepy", sp=0.88, hl={"MICHAEL…": "b", "LEAVE": "y"}, pause=0.6)),  # 0
 ("G", "Michael?", dict(gain=0.9, sp=0.9, hl={"MICHAEL?": "b"}, pause=0.4)),                                # 1
 ("G", "Who is Michael?", dict(hl={"WHO": "b", "MICHAEL?": "b"}, pause=0.3)),                               # 2
 ("H", "I miss you, Michael.", dict(fx="sleepy", sp=0.88, hl={"MISS": "y", "MICHAEL.": "b"}, pause=0.8)),   # 3 -> sits up
 ("G", "Babe! Wake up!", dict(gain=1.1, hl={"WAKE": "b", "UP!": "b"})),                                     # 4
 ("H", "Hmm?", dict(fx="sleepy", hl={"HMM?": "y"})),                                                         # 5
 ("G", "Who's Michael?", dict(gain=1.1, hl={"MICHAEL?": "b"})),                                              # 6
 ("H", "What?", dict(fx="sleepy", hl={"WHAT?": "y"})),                                                       # 7
 ("G", "You were talking about Michael in your sleep!", dict(gain=1.1, hl={"MICHAEL": "b", "SLEEP!": "y"})), # 8
 ("H", "Daniel, I'm sleeping!", dict(gain=1.1, hl={"SLEEPING!": "b"})),                                      # 9
 ("G", "That's what worries me! You're having conversations without me!", dict(hl={"WORRIES": "y", "WITHOUT": "b", "ME!": "b"}, pause=0.5)),  # 10
 ("H", "Maybe it was just a dream.", dict(hl={"DREAM.": "y"})),                                              # 11
 ("G", "A dream about Michael?", dict(hl={"DREAM": "y", "MICHAEL?": "b"})),                                  # 12
 ("H", "I don't even know a Michael!", dict(gain=1.1, hl={"KNOW": "y", "MICHAEL!": "b"})),                   # 13
 ("G", "Then why did you say you missed him?", dict(hl={"MISSED": "b"})),                                    # 14
 ("H", "Maybe he was selling something in my dream!", dict(hl={"SELLING": "y", "DREAM!": "y"})),             # 15
 ("G", "What kind of salesman says \"don't leave me\"?", dict(hl={"SALESMAN": "b", "LEAVE": "y"}, pause=1.0)),  # 16 -> rolls eyes, turns away
 ("H", "Goodnight, Michael...", dict(fx="sleepy", sp=0.88, hl={"GOODNIGHT,": "y", "MICHAEL…": "b"}, pause=0.6)),  # 17 -> jumps out
 ("G", "THAT'S IT! I'M SLEEPING IN THE LIVING ROOM!", dict(say="That's it! I'm sleeping in the living room!", gain=1.3, hl={"IT!": "b", "LIVING": "y", "ROOM!": "y"}, pause=0.4)),  # 18
 ("H", "Daniel! Michael is the name of the character in the movie I watched!", dict(hl={"CHARACTER": "y", "MOVIE": "b"}, pause=0.6)),  # 19
 ("G", "Oh.", dict(gain=0.85, sp=0.85, hl={"OH.": "y"}, pause=1.4)),                                         # 20 -> back to bed
 ("H", "You really got jealous of a dream?", dict(fx="sweet", hl={"JEALOUS": "b", "DREAM?": "y"})),          # 21
 ("G", "I don't compete with people I can't see.", dict(hl={"COMPETE": "y", "CAN'T": "b", "SEE.": "b"})),    # 22
]
