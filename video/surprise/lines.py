TAIL = 2.4
L = [
 ("H", "Why are you smiling like that?", dict(pre=1.0, hl={"SMILING": "y"})),                                         # 0
 ("G", "Nothing.", dict(hl={"NOTHING.": "y"}, sp=0.98)),                                                               # 1
 ("H", "You're acting weird.", dict(hl={"WEIRD.": "y"})),                                                              # 2
 ("G", "Can a man not be happy?", dict(hl={"HAPPY?": "y"})),                                                           # 3
 ("H", "Not when you've been smiling at your phone for twenty minutes.", dict(hl={"TWENTY": "b", "MINUTES.": "b"})),   # 4
 ("G", "Well... let's just say something exciting is happening on Saturday.", dict(hl={"EXCITING": "y", "SATURDAY.": "y"})),  # 5
 ("H", "What's happening?", dict(hl={"HAPPENING?": "y"})),                                                             # 6
 ("G", "I can't tell you. It's a surprise!", dict(hl={"SURPRISE!": "b"}, pause=1.3)),                                  # 7 -> notification
 ("H", "Who's that?", dict(hl={"WHO'S": "y"})),                                                                        # 8
 ("G", "Nobody. Just the restaurant confirming our reservation.", dict(hl={"RESTAURANT": "b", "RESERVATION.": "y"})),  # 9
 ("H", "Restaurant?", dict(hl={"RESTAURANT?": "y"})),                                                                  # 10
 ("G", "I mean... the weather forecast.", dict(hl={"WEATHER": "y", "FORECAST.": "y"})),                                # 11
 ("H", "Daniel.", dict(hl={"DANIEL.": "b"}, sp=0.95, pause=0.4)),                                                      # 12
 ("G", "Okay, fine. It's a fancy restaurant. But that's all you're getting!", dict(hl={"FANCY": "y", "RESTAURANT.": "y", "ALL": "b"})),  # 13
 ("H", "Interesting.", dict(hl={"INTERESTING.": "y"}, sp=0.95, pause=0.9)),                                            # 14
 ("G", "I can't wait to see your face when you walk into that candlelit room with the roses and—", dict(say="I can't wait to see your face when you walk into that candlelit room with the roses and", hl={"CANDLELIT": "y", "ROSES": "b"}, pause=1.1)),  # 15
 ("H", "Candlelit room? Roses?", dict(hl={"CANDLELIT": "y", "ROSES?": "b"})),                                          # 16
 ("G", "I said... candles and groceries.", dict(hl={"GROCERIES.": "y"})),                                              # 17
 ("H", "Groceries?!", dict(gain=1.2, hl={"GROCERIES?!": "b"})),                                                        # 18
 ("G", "Romantic groceries.", dict(hl={"ROMANTIC": "y", "GROCERIES.": "y"}, pause=0.9)),                               # 19
 ("H", "Babe, you've already told me everything.", dict(fx="sweet", hl={"EVERYTHING.": "y"})),                         # 20
 ("G", "No, I haven't!", dict(hl={"HAVEN'T!": "b"})),                                                                  # 21
 ("H", "Restaurant, roses, candles. What's left?", dict(hl={"RESTAURANT,": "y", "ROSES,": "y", "CANDLES.": "y", "LEFT?": "b"})),  # 22
 ("G", "The surprise!", dict(hl={"SURPRISE!": "y"})),                                                                  # 23
 ("H", "What surprise?", dict(hl={"SURPRISE?": "y"})),                                                                 # 24
 ("G", "The proposal!", dict(gain=1.15, hl={"PROPOSAL!": "b"}, pause=2.0)),                                            # 25 -> silence
 ("H", "THE WHAT?!", dict(say="The what?!", gain=1.3, hl={"WHAT?!": "b"}, pause=0.5)),                                  # 26
 ("G", "...I should've just ordered pizza.", dict(hl={"PIZZA.": "b"}, sp=0.95, pause=0.4)),                            # 27
 ("H", "Daniel, come back here!", dict(gain=1.2, hl={"COME": "y", "BACK": "y", "HERE!": "b"}, pause=0.2)),              # 28
]
