How much should a new observation count?
Scholar Pal · Worked example

A sensor emits scalar readings. To average without storing history, maintain a count and a mean. For n > 1, the previous sum is (n − 1) times the old mean. Add the latest reading and divide by n. Equivalently add the residual divided by n to the old mean. For readings 4, 4, 4, 12 the result is 6.
A historical average adapts slowly to abrupt shifts. No sensor performance was measured.
Related streaming statistics: B. P. Welford (1962), Note on a Method for Calculating Corrected Sums of Squares and Products, doi:10.1080/00401706.1962.10490022.
