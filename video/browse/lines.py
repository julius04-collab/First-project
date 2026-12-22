TAIL = 2.4
L = [
 ("H", "Babe, let's just look around.", dict(pre=1.0, fx="sweet", hl={"JUST": "y", "LOOK": "y"})),                     # 0
 ("G", "Okay. Just looking.", dict(hl={"LOOKING.": "y"})),                                                              # 1
 ("H", "Oh my goodness! Look at this bag!", dict(gain=1.1, fx="sweet", hl={"GOODNESS!": "y", "BAG!": "b"})),            # 2
 ("G", "Nice. Let's keep moving.", dict(hl={"MOVING.": "y"})),                                                          # 3
 ("H", "I'm just checking the price.", dict(hl={"PRICE.": "y"})),                                                       # 4
 ("H", "It's actually on sale!", dict(fx="sweet", hl={"SALE!": "b"}, pause=2.0)),                                       # 5 -> later
 ("G", "I thought we were just browsing.", dict(hl={"BROWSING.": "y"})),                                                # 6
 ("H", "We are!", dict(fx="sweet", hl={"ARE!": "y"})),                                                                  # 7
 ("G", "Then what's in the bags?", dict(hl={"BAGS?": "b"})),                                                            # 8
 ("H", "Things I found while browsing.", dict(fx="sweet", hl={"FOUND": "y", "BROWSING.": "y"})),                        # 9
 ("G", "How much did you spend?", dict(hl={"SPEND?": "b"})),                                                            # 10
 ("H", "Don't worry. Everything was discounted.", dict(hl={"DISCOUNTED.": "y"})),                                       # 11
 ("G", "Discounted from what? A house?!", dict(gain=1.2, hl={"HOUSE?!": "b"}, pause=0.5)),                              # 12
 ("H", "Wait! Let's check that store too.", dict(hl={"STORE": "y"})),                                                   # 13
 ("G", "No. We came here to look around.", dict(hl={"NO.": "b", "LOOK": "y"})),                                         # 14
 ("H", "Exactly. I haven't finished looking.", dict(hl={"FINISHED": "y"})),                                             # 15
 ("G", "You've bought enough things to open your own store!", dict(gain=1.15, hl={"OWN": "b", "STORE!": "b"})),         # 16
 ("H", "You're being dramatic.", dict(hl={"DRAMATIC.": "y"}, pause=0.4)),                                               # 17
 ("H", "What do you think of this one?", dict(fx="sweet", hl={"THIS": "y"})),                                           # 18
 ("G", "I think we should leave.", dict(hl={"LEAVE.": "b"}, pause=2.2)),                                                # 19 -> cashier
 ("G", "That's it. I'm not carrying anything else.", dict(hl={"NOT": "b", "CARRYING": "y"})),                           # 20
 ("H", "Okay, babe. Just hold this one.", dict(fx="sweet", hl={"HOLD": "y"})),                                          # 21
 ("G", "Fine. But we're going home after this.", dict(hl={"HOME": "y"})),                                               # 22
 ("H", "Of course!", dict(fx="sweet", hl={"COURSE!": "y"}, pause=0.5)),                                                 # 23
 ("H", "Wait! Shoes!", dict(gain=1.25, hl={"SHOES!": "b"}, pause=1.6)),                                                 # 24 -> bags down
 ("G", "Does anyone know how to return a girlfriend?", dict(hl={"RETURN": "b", "GIRLFRIEND?": "y"}, sp=0.97, pause=0.3)),  # 25
]
