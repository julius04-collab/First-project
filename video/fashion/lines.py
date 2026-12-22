TAIL = 2.4
L = [
 ("H", "Babe, how do I look?", dict(pre=1.8, fx="sweet", hl={"LOOK?": "y"})),                                         # 0
 ("G", "Beautiful. Obviously.", dict(hl={"BEAUTIFUL.": "y", "OBVIOUSLY.": "y"})),                                     # 1
 ("H", "Okay, but which looks better? This red dress or the black one?", dict(hl={"RED": "b", "BLACK": "y"})),         # 2
 ("G", "The red one.", dict(hl={"RED": "b"})),                                                                         # 3
 ("H", "Why?", dict(hl={"WHY?": "y"})),                                                                                # 4
 ("G", "Because... red is the colour of love.", dict(say="Because... red is the color of love.", hl={"LOVE.": "b"})),  # 5
 ("H", "And black?", dict(hl={"BLACK?": "y"})),                                                                        # 6
 ("G", "The colour of darkness.", dict(say="The color of darkness.", hl={"DARKNESS.": "y"}, sp=0.95, pause=2.0)),      # 7 -> sus + change
 ("H", "What about this one?", dict(fx="sweet", hl={"THIS": "y"})),                                                    # 8
 ("G", "Actually, this one is better.", dict(hl={"BETTER.": "y"})),                                                    # 9
 ("H", "But you just said the red one!", dict(gain=1.15, hl={"RED": "b"})),                                            # 10
 ("G", "I've reconsidered. Black is timeless.", dict(hl={"RECONSIDERED.": "y", "TIMELESS.": "y"})),                    # 11
 ("H", "Timeless?", dict(hl={"TIMELESS?": "y"})),                                                                      # 12
 ("G", "Yes. It doesn't have an expiry date.", dict(hl={"EXPIRY": "b", "DATE.": "b"}, pause=1.3)),                     # 13 -> stare
 ("H", "So which one should I wear tonight?", dict(hl={"TONIGHT?": "y"})),                                             # 14
 ("G", "Both.", dict(hl={"BOTH.": "b"}, pause=0.3)),                                                                   # 15
 ("H", "Both?!", dict(gain=1.2, hl={"BOTH?!": "b"})),                                                                  # 16
 ("G", "Yes. Red on top, black on the bottom. Fashion is about creativity.", dict(hl={"RED": "b", "BLACK": "y", "CREATIVITY.": "y"})),  # 17
 ("H", "Daniel, that's not an outfit. That's a warning sign.", dict(hl={"OUTFIT.": "y", "WARNING": "b", "SIGN.": "b"}, pause=1.6)),  # 18 -> pause
 ("G", "You're welcome. I think I should start a fashion channel.", dict(hl={"WELCOME.": "y", "FASHION": "y", "CHANNEL.": "y"}, pause=1.4)),  # 19 -> change red
 ("H", "Fine. I'll wear this one.", dict(hl={"THIS": "y"})),                                                           # 20
 ("G", "Excellent choice. I knew you'd listen to the expert.", dict(hl={"EXCELLENT": "y", "EXPERT.": "b"})),           # 21
 ("H", "You know what? I'm going to ask Jessica instead.", dict(hl={"JESSICA": "y"})),                                 # 22
 ("G", "Why? You don't trust my fashion sense?", dict(hl={"TRUST": "y", "SENSE?": "y"})),                              # 23
 ("H", "I trust you.", dict(fx="sweet", hl={"TRUST": "y"})),                                                           # 24
 ("G", "Really?", dict(hl={"REALLY?": "y"}, pause=0.3)),                                                               # 25
 ("H", "To never give fashion advice again.", dict(hl={"NEVER": "b", "AGAIN.": "y"}, pause=0.9)),                      # 26
 ("G", "My fashion career is officially over.", dict(hl={"OFFICIALLY": "y", "OVER.": "b"}, sp=0.95, pause=0.3)),       # 27
]
