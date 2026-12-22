TAIL = 2.6
L = [
 ("H", "Babe, how much do you earn every month?", dict(pre=0.6, fx="sweet", hl={"EARN": "y", "MONTH?": "y"})),        # 0
 ("G", "Why?", dict(hl={"WHY?": "b"}, sp=0.95)),                                                                     # 1
 ("H", "I'm just curious.", dict(fx="sweet", hl={"CURIOUS.": "y"})),                                                 # 2
 ("G", "Curiosity is a dangerous thing.", dict(hl={"DANGEROUS": "b"})),                                              # 3
 ("H", "Daniel, just tell me.", dict(hl={"TELL": "y"})),                                                             # 4
 ("G", "Enough to survive.", dict(hl={"SURVIVE.": "y"})),                                                            # 5
 ("H", "That's not a number!", dict(gain=1.2, hl={"NUMBER!": "b"}, pause=0.4)),                                      # 6
 ("H", "Okay, how much do you spend on food?", dict(hl={"FOOD?": "y"})),                                             # 7
 ("G", "Why are you asking?", dict(hl={"ASKING?": "y"})),                                                            # 8
 ("H", "How much is your rent?", dict(hl={"RENT?": "y"})),                                                           # 9
 ("G", "Why are you interviewing me?", dict(hl={"INTERVIEWING": "b"})),                                              # 10
 ("H", "I'm trying to understand your finances.", dict(hl={"FINANCES.": "y"})),                                      # 11
 ("G", "You sound like the tax department.", dict(hl={"TAX": "b", "DEPARTMENT.": "b"})),                             # 12
 ("H", "At least the tax department gets answers!", dict(gain=1.15, hl={"ANSWERS!": "b"}, pause=0.6)),               # 13 -> phone
 ("H", "I did some calculations.", dict(hl={"CALCULATIONS.": "y"})),                                                 # 14
 ("G", "Calculations?", dict(hl={"CALCULATIONS?": "b"})),                                                            # 15
 ("H", "Based on your lifestyle, your expenses and those expensive headphones you bought...", dict(hl={"LIFESTYLE,": "y", "EXPENSES": "y", "HEADPHONES": "b"})),  # 16
 ("G", "Wait. You've been investigating me?", dict(hl={"INVESTIGATING": "b"})),                                      # 17
 ("H", "I estimate you earn around $4,000 a month.", dict(say="I estimate you earn around four thousand dollars a month.", hl={"$4,000": "b"}, pause=0.4)),  # 18
 ("G", "FOUR THOUSAND?!", dict(say="Four thousand?!", gain=1.3, hl={"FOUR": "b", "THOUSAND?!": "b"})),               # 19
 ("H", "So I'm close?", dict(fx="sweet", hl={"CLOSE?": "y"})),                                                       # 20
 ("G", "You're close to ruining my life!", dict(gain=1.15, hl={"RUINING": "b", "LIFE!": "y"}, pause=0.4)),           # 21
 ("H", "So how much do you actually earn?", dict(hl={"ACTUALLY": "y"})),                                             # 22
 ("G", "I earn enough to know I shouldn't have answered this question.", dict(hl={"SHOULDN'T": "b"})),               # 23
 ("H", "Daniel!", dict(gain=1.25, hl={"DANIEL!": "b"})),                                                             # 24
 ("G", "Fine. I'll tell you.", dict(hl={"TELL": "y"}, pause=0.6)),                                                   # 25 -> leans in
 ("G", "I earn... money.", dict(gain=0.75, sp=0.88, hl={"MONEY.": "b"}, pause=1.4)),                                 # 26 -> pillow grab
 ("G", "And apparently, I spend most of it on surviving this relationship!", dict(hl={"SURVIVING": "y", "RELATIONSHIP!": "b"}, pause=0.2)),  # 27
]
