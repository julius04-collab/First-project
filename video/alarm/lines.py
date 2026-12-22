TAIL = 2.6
L = [
 ("H", "Daniel! Wake up! You're going to be late!", dict(pre=1.2, gain=1.15, hl={"WAKE": "b", "UP!": "b", "LATE!": "y"})),   # 0
 ("G", "Five more minutes...", dict(fx="sleepy", sp=0.88, hl={"FIVE": "y", "MINUTES…": "y"})),                             # 1
 ("H", "You've said that four times!", dict(gain=1.15, hl={"FOUR": "b", "TIMES!": "b"})),                                  # 2
 ("G", "Then give me one more.", dict(fx="sleepy", sp=0.9, hl={"ONE": "y", "MORE.": "y"}, pause=3.2)),                     # 3 -> sigh, leaves, later card
 ("H", "Daniel! Your alarm has been ringing for ten minutes!", dict(gain=1.15, hl={"ALARM": "y", "TEN": "b", "MINUTES!": "b"})),  # 4
 ("G", "I didn't hear it.", dict(fx="sleepy", sp=0.92, hl={"HEAR": "y"})),                                                 # 5
 ("H", "It's literally beside your ear!", dict(gain=1.15, hl={"LITERALLY": "y", "EAR!": "b"})),                            # 6
 ("G", "My brain has a noise filter.", dict(fx="sleepy", sp=0.92, hl={"NOISE": "y", "FILTER.": "y"})),                     # 7
 ("H", "Apparently, it filters out responsibility too.", dict(hl={"RESPONSIBILITY": "b"}, pause=1.2)),                    # 8 -> evil smile
 ("H", "Okay, babe. Close your eyes. I have a surprise.", dict(fx="sweet", hl={"SURPRISE.": "y"})),                        # 9
 ("G", "Is it breakfast?", dict(fx="sleepy", sp=0.95, hl={"BREAKFAST?": "y"})),                                           # 10
 ("H", "Something better.", dict(fx="sweet", hl={"BETTER.": "y"}, pause=0.7)),                                             # 11 -> presses play
 ("R", "WAKE UP! SUCCESS DOESN'T WAIT FOR SLEEPY PEOPLE!", dict(say="Wake up! Success doesn't wait for sleepy people!", fx="mega", gain=1.3, sp=1.0, hl={"WAKE": "b", "UP!": "b", "SUCCESS": "y", "SLEEPY": "y"}, pause=0.2)),  # 12
 ("G", "WHAT IS THAT?!", dict(say="What is that?!", gain=1.3, hl={"WHAT": "b", "THAT?!": "b"})),                            # 13
 ("H", "Your new alarm clock.", dict(hl={"ALARM": "y", "CLOCK.": "y"})),                                                   # 14
 ("G", "Turn that thing off!", dict(gain=1.2, hl={"OFF!": "b"})),                                                          # 15
 ("H", "You wanted five more minutes. I decided to motivate you.", dict(hl={"FIVE": "y", "MOTIVATE": "b"})),               # 16
 ("G", "I'm awake! I'm awake!", dict(gain=1.2, hl={"AWAKE!": "y"}, pause=0.8)),                                            # 17 -> she switches off
 ("G", "You know what? Tomorrow, I'm waking you up at 5 AM.", dict(say="You know what? Tomorrow, I'm waking you up at five A M.", hl={"5": "b", "AM.": "b"})),  # 18
 ("H", "I wake up at 6.", dict(say="I wake up at six.", hl={"6.": "y"})),                                                  # 19
 ("G", "Exactly. I'll wake you up one hour early.", dict(hl={"ONE": "y", "HOUR": "y", "EARLY.": "y"}, pause=1.4)),         # 20 -> she reaches for phone
 ("G", "Why are you opening the recording again?!", dict(gain=1.2, hl={"RECORDING": "b", "AGAIN?!": "b"}, pause=0.2)),    # 21 -> runs
]
