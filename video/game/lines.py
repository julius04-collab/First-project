TAIL = 2.4
L = [
 ("H", "It's just a game, babe. Relax.", dict(pre=0.7, fx="sweet", hl={"JUST": "y", "GAME,": "y", "RELAX.": "y"})),    # 0
 ("G", "I am relaxed.", dict(hl={"RELAXED.": "b"}, pause=1.2)),                                                      # 1 -> she moves
 ("G", "WAIT! What are you doing?!", dict(say="Wait! What are you doing?!", gain=1.3, hl={"WAIT!": "b", "DOING?!": "y"})),  # 2
 ("H", "Playing my turn.", dict(hl={"TURN.": "y"})),                                                                 # 3
 ("G", "That's illegal!", dict(gain=1.2, hl={"ILLEGAL!": "b"})),                                                     # 4
 ("H", "It's a board game, Daniel!", dict(hl={"BOARD": "y", "GAME,": "y"}, pause=1.1)),                              # 5 -> rolls dice
 ("G", "You rolled that too hard.", dict(hl={"TOO": "y", "HARD.": "y"})),                                            # 6
 ("H", "What does that even mean?", dict(hl={"MEAN?": "y"})),                                                        # 7
 ("G", "You're manipulating the dice.", dict(hl={"MANIPULATING": "b", "DICE.": "y"})),                               # 8
 ("H", "You think I'm cheating?", dict(hl={"CHEATING?": "b"})),                                                      # 9
 ("G", "I'm not saying you're cheating. I'm saying your behaviour is suspicious.", dict(say="I'm not saying you're cheating. I'm saying your behavior is suspicious.", hl={"SUSPICIOUS.": "b"})),  # 10
 ("H", "You need help.", dict(hl={"HELP.": "y"}, pause=1.0)),                                                        # 11 -> moves
 ("G", "Hold on! You skipped a space!", dict(gain=1.2, hl={"SKIPPED": "b", "SPACE!": "y"})),                         # 12
 ("H", "No, I didn't.", dict(hl={"DIDN'T.": "y"})),                                                                  # 13
 ("G", "I saw it!", dict(gain=1.15, hl={"SAW": "y"})),                                                               # 14
 ("H", "Daniel, look at the board!", dict(hl={"BOARD!": "y"}, pause=1.3)),                                           # 15 -> inspects
 ("G", "Hmm. Interesting.", dict(sp=0.92, hl={"INTERESTING.": "y"})),                                                # 16
 ("H", "What?", dict(hl={"WHAT?": "y"})),                                                                            # 17
 ("G", "You were right.", dict(hl={"RIGHT.": "y"})),                                                                 # 18
 ("H", "Thank you.", dict(fx="sweet", hl={"THANK": "y"})),                                                           # 19
 ("G", "But I'm still watching you.", dict(hl={"WATCHING": "b"}, pause=1.2)),                                        # 20 -> she wins
 ("H", "YES! I WON!", dict(say="Yes! I won!", gain=1.3, hl={"WON!": "b"})),                                          # 21
 ("G", "This game is poorly designed.", dict(hl={"POORLY": "y", "DESIGNED.": "y"})),                                 # 22
 ("H", "You just lost!", dict(hl={"LOST!": "b"})),                                                                   # 23
 ("G", "The rules are clearly biased.", dict(hl={"BIASED.": "b"})),                                                  # 24
 ("H", "You made the rules!", dict(gain=1.2, hl={"YOU": "b", "MADE": "b"}, pause=0.4)),                              # 25
 ("G", "I'm appealing this result.", dict(hl={"APPEALING": "b"})),                                                   # 26
 ("H", "To who?", dict(hl={"WHO?": "y"})),                                                                           # 27
 ("G", "The game manufacturer.", dict(hl={"MANUFACTURER.": "y"}, pause=0.7)),                                        # 28
 ("H", "I need a hobby that doesn't involve him.", dict(hl={"HOBBY": "y", "HIM.": "b"}, sp=0.97, pause=0.3)),        # 29
]
