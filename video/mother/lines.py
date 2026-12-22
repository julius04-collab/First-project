TAIL = 2.6
L = [
 ("H", "Babe, I have a question.", dict(pre=0.6, fx="sweet", hl={"QUESTION.": "y"})),                                     # 0
 ("G", "That sentence never ends well.", dict(hl={"NEVER": "b", "WELL.": "y"})),                                         # 1
 ("H", "Who's more important to you? Me or your mother?", dict(hl={"ME": "y", "MOTHER?": "b"}, pause=1.8)),             # 2 -> freeze
 ("G", "Can I phone a friend?", dict(hl={"PHONE": "y", "FRIEND?": "y"})),                                                # 3
 ("H", "Daniel!", dict(gain=1.25, hl={"DANIEL!": "b"})),                                                                 # 4
 ("G", "Okay, okay. You're both important.", dict(hl={"BOTH": "y"})),                                                   # 5
 ("H", "That's not what I asked.", dict(hl={"NOT": "b", "ASKED.": "y"})),                                                # 6
 ("G", "My mother gave birth to me. You came into my life later.", dict(hl={"BIRTH": "y", "LATER.": "b"})),               # 7
 ("H", "So she's more important?", dict(hl={"MORE": "y", "IMPORTANT?": "b"})),                                           # 8
 ("G", "No! I'm just explaining the timeline.", dict(hl={"NO!": "b", "TIMELINE.": "y"})),                                # 9
 ("H", "The timeline?!", dict(gain=1.25, hl={"TIMELINE?!": "b"}, pause=0.4)),                                            # 10
 ("G", "Yes. It's a historical fact, not a ranking.", dict(hl={"HISTORICAL": "y", "FACT,": "y", "RANKING.": "b"})),      # 11
 ("H", "You're making it worse.", dict(hl={"WORSE.": "b"})),                                                             # 12
 ("G", "Listen, my mother is my mother, and you're my future.", dict(hl={"FUTURE.": "y"})),                              # 13
 ("H", "Your future?", dict(fx="sweet", hl={"FUTURE?": "y"})),                                                           # 14
 ("G", "Yes! You're the person I want to spend my life with.", dict(hl={"LIFE": "y"}, pause=0.9)),                       # 15 -> she smiles
 ("H", "That's sweet.", dict(fx="sweet", hl={"SWEET.": "y"})),                                                           # 16
 ("G", "Thank goodness. I think I survived.", dict(hl={"SURVIVED.": "y"}, pause=0.3)),                                   # 17
 ("H", "So if we get married, you'll choose me over your mother?", dict(hl={"MARRIED,": "y", "MOTHER?": "b"}, pause=1.3)),  # 18 -> smile gone
 ("G", "You know what? I think we should all sit down and discuss this.", dict(hl={"ALL": "y", "DISCUSS": "y"})),        # 19
 ("H", "All?", dict(hl={"ALL?": "b"})),                                                                                  # 20
 ("G", "Yes. You, me and my mother.", dict(hl={"MOTHER.": "b"})),                                                        # 21
 ("H", "Why does your mother need to be involved?", dict(hl={"INVOLVED?": "y"})),                                        # 22
 ("G", "Because I don't want to make this decision without legal representation.", dict(hl={"LEGAL": "b", "REPRESENTATION.": "b"}, pause=1.5)),  # 23 -> pillow
 ("G", "And there goes my future!", dict(hl={"FUTURE!": "b"}, gain=1.1, pause=0.2)),                                     # 24
]
