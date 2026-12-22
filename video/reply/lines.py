TAIL = 2.4
L = [
 ("G", "Babe, are you free?", dict(pre=0.8, hl={"FREE?": "y"}, pause=1.5)),                                                # 0 -> no reply
 ("G", "Babe?", dict(hl={"BABE?": "y"}, pause=1.1)),                                                                         # 1
 ("G", "She's online!", dict(gain=1.15, hl={"ONLINE!": "b"})),                                                               # 2
 ("G", "Hello???", dict(hl={"HELLO???": "y"}, pause=0.5)),                                                                    # 3
 ("G", "She was online two minutes ago. She watched my story. She even liked someone's post!", dict(hl={"ONLINE": "y", "STORY.": "y", "LIKED": "b", "POST!": "y"})),  # 4 pacing
 ("G", "Are you ignoring me?", dict(hl={"IGNORING": "b"}, pause=1.4)),                                                       # 5 -> typing...
 ("H", "Sorry babe. I was busy.", dict(fx="sweet", hl={"BUSY.": "y"})),                                                      # 6 (text)
 ("G", "Busy doing what?", dict(hl={"WHAT?": "y"})),                                                                          # 7
 ("H", "Watching videos.", dict(fx="sweet", hl={"VIDEOS.": "b"}, pause=1.9)),                                                # 8 -> stares, she walks in
 ("G", "So you had time to watch videos but not reply to me?", dict(hl={"VIDEOS": "y", "REPLY": "b"})),                      # 9
 ("H", "Babe, I was relaxing.", dict(fx="sweet", hl={"RELAXING.": "y"})),                                                    # 10
 ("G", "You couldn't type three words?", dict(hl={"THREE": "b", "WORDS?": "y"})),                                            # 11
 ("H", "I didn't know I was taking an examination.", dict(hl={"EXAMINATION.": "b"})),                                       # 12
 ("G", "I was worried!", dict(gain=1.1, hl={"WORRIED!": "y"})),                                                              # 13
 ("H", "You sent me eleven question marks!", dict(gain=1.15, hl={"ELEVEN": "b", "QUESTION": "y", "MARKS!": "y"}, pause=0.5)), # 14
 ("H", "Anyway, what did you want?", dict(hl={"WANT?": "y"})),                                                               # 15
 ("G", "Nothing.", dict(hl={"NOTHING.": "y"})),                                                                              # 16
 ("H", "Nothing?", dict(hl={"NOTHING?": "b"})),                                                                              # 17
 ("G", "I just wanted to ask if you'd seen my charger.", dict(hl={"CHARGER.": "y"}, pause=0.9)),                             # 18 -> pulls charger
 ("H", "You mean this?", dict(fx="sweet", hl={"THIS?": "y"}, pause=0.3)),                                                    # 19
 ("G", "YOU HAD MY CHARGER THE WHOLE TIME?!", dict(say="You had my charger the whole time?!", gain=1.3, hl={"CHARGER": "b", "WHOLE": "y", "TIME?!": "b"})),  # 20
 ("H", "And you had my attention. You just wasted it.", dict(hl={"ATTENTION.": "y", "WASTED": "b"}, pause=0.8)),             # 21
 ("G", "I need to start charging my relationship.", dict(hl={"CHARGING": "b", "RELATIONSHIP.": "y"}, sp=0.97, pause=0.3)),   # 22
]
