TAIL = 2.4
L = [
 ("H", "Babe, take a picture of me.", dict(pre=0.8, fx="sweet", hl={"PICTURE": "y"})),                              # 0
 ("G", "Easy. I'm a professional photographer.", dict(hl={"PROFESSIONAL": "b", "PHOTOGRAPHER.": "y"})),             # 1
 ("H", "Just make sure I look good.", dict(fx="sweet", hl={"GOOD.": "y"})),                                          # 2
 ("G", "Don't worry. Trust me.", dict(hl={"TRUST": "y"}, pause=0.8)),                                                # 3 -> click
 ("H", "Let me see.", dict(hl={"SEE.": "y"}, pause=0.4)),                                                            # 4
 ("H", "DANIEL! WHY IS MY HEAD CUT OFF?!", dict(say="Daniel! Why is my head cut off?!", gain=1.3, hl={"HEAD": "b", "CUT": "b", "OFF?!": "b"})),  # 5
 ("G", "The background looks beautiful though.", dict(hl={"BACKGROUND": "y", "BEAUTIFUL": "y"})),                    # 6
 ("H", "Okay. Take another one. This time, hold the phone properly.", dict(hl={"PROPERLY.": "b"}, pause=0.8)),      # 7 -> click
 ("H", "Why am I so far away?!", dict(gain=1.2, hl={"FAR": "b", "AWAY?!": "b"})),                                    # 8
 ("G", "You said you wanted the background.", dict(hl={"BACKGROUND.": "y"})),                                        # 9
 ("H", "I WANT TO BE IN THE PICTURE!", dict(say="I want to be in the picture!", gain=1.3, hl={"IN": "b", "PICTURE!": "b"})),  # 10
 ("G", "You are in the picture.", dict(hl={"ARE": "y"})),                                                            # 11
 ("H", "I LOOK LIKE A DOT!", dict(say="I look like a dot!", gain=1.3, hl={"DOT!": "b"}, pause=0.4)),                 # 12
 ("H", "Give me the phone. I'll show you.", dict(hl={"SHOW": "y"})),                                                 # 13
 ("H", "See? Just like this.", dict(fx="sweet", hl={"THIS.": "y"}, pause=0.9)),                                      # 14 -> click
 ("H", "Why is it blurry?!", dict(gain=1.2, hl={"BLURRY?!": "b"})),                                                  # 15
 ("G", "I was breathing.", dict(hl={"BREATHING.": "y"})),                                                            # 16
 ("H", "YOU WERE WHAT?!", dict(say="You were what?!", gain=1.3, hl={"WHAT?!": "b"})),                                 # 17
 ("G", "I didn't know photography required holding my breath!", dict(hl={"HOLDING": "y", "BREATH!": "b"}, pause=0.4)),  # 18
 ("H", "Forget it. I'll take a selfie.", dict(hl={"SELFIE.": "y"}, pause=0.9)),                                      # 19 -> selfie
 ("G", "Wow! That's a great picture.", dict(hl={"GREAT": "y"})),                                                     # 20
 ("H", "See? That's how you do it.", dict(fx="sweet", hl={"HOW": "y"})),                                             # 21
 ("G", "So... can I be in one?", dict(hl={"ONE?": "y"})),                                                            # 22
 ("H", "Sure.", dict(fx="sweet", hl={"SURE.": "y"}, pause=1.3)),                                                     # 23 -> couple selfie
 ("H", "Daniel!", dict(gain=1.25, hl={"DANIEL!": "b"})),                                                             # 24
 ("G", "At least this time, nobody's head got cut off.", dict(hl={"NOBODY'S": "y", "HEAD": "b"}, sp=0.97, pause=0.3)),  # 25
]
