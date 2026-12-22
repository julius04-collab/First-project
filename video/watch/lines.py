TAIL = 2.4
L = [
 ("H", "Let's watch a movie!", dict(pre=0.6, fx="sweet", hl={"MOVIE!": "y"})),                                  # 0
 ("G", "Great! I'll choose.", dict(hl={"I'LL": "y", "CHOOSE.": "y"})),                                           # 1
 ("H", "No, let's choose together.", dict(hl={"TOGETHER.": "b"})),                                               # 2
 ("G", "Action movie?", dict(pause=0.5, hl={"ACTION": "y"})),                                                               # 3
 ("H", "No. Something romantic.", dict(fx="sweet", hl={"ROMANTIC.": "y"})),                                      # 4
 ("G", "Romance? I'd rather watch paint dry.", dict(hl={"PAINT": "b", "DRY.": "b"})),                            # 5
 ("H", "Then watch it alone.", dict(hl={"ALONE.": "b"}, pause=0.5)),                                             # 6
 ("G", "Comedy?", dict(pause=0.5, hl={"COMEDY?": "y"})),                                                                    # 7
 ("H", "We've seen it.", dict(pause=0.7, hl={"SEEN": "y"})),                                                                # 8
 ("G", "Horror?", dict(pause=0.5, hl={"HORROR?": "y"})),                                                                    # 9
 ("H", "I don't like horror.", dict(pause=0.7, hl={"HORROR.": "b"})),                                                       # 10
 ("G", "Documentary?", dict(pause=0.5, hl={"DOCUMENTARY?": "y"})),                                                          # 11
 ("H", "Too boring.", dict(pause=0.7, hl={"BORING.": "b"})),                                                                # 12
 ("G", "What about this one?", dict(pause=0.5, hl={"THIS": "y"})),                                                          # 13
 ("H", "The poster looks depressing.", dict(pause=0.7, hl={"DEPRESSING.": "b"})),                                           # 14
 ("G", "We're choosing a movie, not adopting a child!", dict(gain=1.2, hl={"ADOPTING": "b", "CHILD!": "b"}, pause=0.5)),  # 15
 ("H", "Fine. You choose.", dict(hl={"YOU": "y", "CHOOSE.": "y"})),                                              # 16
 ("G", "Really?", dict(hl={"REALLY?": "y"})),                                                                    # 17
 ("H", "Yes.", dict(hl={"YES.": "y"}, pause=0.8)),                                                               # 18 -> picks action
 ("H", "Wait! Not that one.", dict(gain=1.1, hl={"NOT": "b", "THAT": "b"})),                                     # 19
 ("G", "YOU SAID I SHOULD CHOOSE!", dict(say="You said I should choose!", gain=1.3, hl={"YOU": "b", "SAID": "b", "CHOOSE!": "y"})),  # 20
 ("H", "I said choose. I didn't say choose that.", dict(hl={"THAT.": "b"}, pause=0.8)),                          # 21 -> drops remote
 ("G", "I'm going to need a committee.", dict(hl={"COMMITTEE.": "y"}, pause=0.9)),                               # 22 -> clock
 ("H", "Wow. We've spent an hour choosing a movie.", dict(hl={"HOUR": "b"})),                                    # 23
 ("G", "Finally! So what are we watching?", dict(hl={"FINALLY!": "y", "WATCHING?": "y"})),                       # 24
 ("H", "Nothing. I'm sleepy.", dict(fx="sweet", hl={"NOTHING.": "b", "SLEEPY.": "y"}, pause=0.9)),               # 25 -> lies down
 ("G", "Wait! So we didn't watch anything?", dict(hl={"ANYTHING?": "y"})),                                       # 26
 ("H", "We watched you scroll for an hour.", dict(fx="sweet", sp=0.95, hl={"SCROLL": "y", "HOUR.": "b"}, pause=0.7)),  # 27
 ("G", "Best movie I've ever seen.", dict(sp=0.95, hl={"BEST": "y", "MOVIE": "y"}, pause=0.3)),                  # 28
]
