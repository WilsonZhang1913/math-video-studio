"""New educational segments, separate from the previously blocked opening clip."""
ANNOUNCEMENTS=[
(12,'The Counter. It adds one each turn. The first four terms are one, two, three, and four.'),
(14,'The Doubler. It gives twice the turn number. The first four terms are two, four, six, and eight.'),
(22,'The Jumper. It multiplies ten copies of the turn number. Its first four terms are one; one thousand twenty-four; fifty-nine thousand forty-nine; and one million, forty-eight thousand, five hundred seventy-six.'),
(14,'The Exponential Doubler. Its answer doubles each turn. The first four terms are two, four, eight, and sixteen.'),
(14,'The Tripler. Its answer triples each turn. The first four terms are three, nine, twenty-seven, and eighty-one.'),
(16,'The Warper. Its answer becomes four times larger each turn. First four terms: four, sixteen, sixty-four, and two hundred fifty-six.'),
(30,'The Tower. It stacks powers, using n copies of n. The first terms are one; four; seven trillion, six hundred twenty-five billion, five hundred ninety-seven million, four hundred eighty-four thousand, nine hundred eighty-seven; and two raised to the power of two raised to five hundred thirteen.'),
(22,'The Devourer. It uses the Ackermann rule, with deeper layers of repetition as n grows. Its first four terms are three, seven, sixty-one, then a tower of seven twos, minus three.')
]
ACKERMANN=[
(24,'Ackermann feeds its answers back into its own rule. Think of boxes inside boxes. Increasing its inputs asks for deeper layers of repetition. That is why a few small inputs can lead to such huge answers.'),
(24,'In computing, Ackermann helps us study computable rules and recursion. Its slow-growing inverse appears in union-find, which keeps track of connected groups. So this number monster has a surprisingly practical little cousin!')
]
GOOGOL=[(24,"That was a googol: one with a hundred zeros. It shows how a number can be enormous and still finite. It even inspired Google's name! Short notation helps us discuss huge counts without writing every digit.")]
GRAHAM=[
(24,"Graham's sequence starts with three, four up-arrows, three. Each next step uses the previous answer as its number of arrows. Graham's number is the sixty-fourth term. It came from a real mathematical problem about patterns."),
(24,"At matching small step numbers, Graham's sequence is the heavyweight here! It uses the last answer to choose its next arrow count. But Graham's number is just step sixty-four. Ackermann can eventually pass that fixed number by taking bigger inputs.")
]
TRANSITION=(6,'Round complete! Bigger target next. Back to turn one.')
