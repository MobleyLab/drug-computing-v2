# PharmSci 175/275 — A3 bonus: Why doesn't the split matter here?

*Optional, open to both courses. Attempt it after Tasks 1–4 are finished;
it reuses your Task 1 descriptors, your Task 2 cross-validation setup and
your Task 4(a) noise floor.*

This is a bonus, not a trap: there is no penalty for skipping it, and the
written answers matter more than the numbers.

In Session 10 you learned that a random train/test split flatters a model and
a scaffold split tells you the truth. On this dataset, that effect is so small
you cannot measure it. Find out whether that is true, then explain why.

**(a)** Run 5-fold cross-validation on the training set two ways — folds
assigned at random, and folds grouped by Bemis–Murcko scaffold so no scaffold
spans two folds. Report the mean MAE for each.

Then report something most people skip: **the standard deviation across the
five folds, for each split.** You now have two differences to compare — the
one between the two splitting strategies, and the one between folds of the
same strategy. Say which is bigger, and what that means for any claim you
could make about the first.

Expect a small gap in the textbook direction. Expect it to be several times
smaller than your fold-to-fold scatter. **A difference smaller than your own
error bars is not a result**, and the honest report of (a) is a sentence
saying so, not a number presented as a finding.

**(b)** Find the reason. Count the **Bemis–Murcko scaffolds** in the training
set: how many unique scaffolds for how many compounds? What fraction of
scaffolds appear exactly once? Explain in one sentence why that makes a
random split of this particular dataset behave like a scaffold split.

**(c)** So where *is* the generalisation gap? Compare your cross-validated
MAE on the training set to your MAE on Analog Set 2.

You will likely find a shift towards Analog Set 2 — ours was about +0.04 for
the Task 1 baseline and +0.014 once fingerprints were added — but notice how
small it is, and that the second of those is about the size of the fold
scatter you measured in (a). Depending on your model, it may come out either
sign. So do not report it as a clean generalisation penalty. Report what it
is: another difference of a few hundredths.

Then put all of these next to the noise floor from Task 4(a). The random
split, the scaffold split and Analog Set 2 disagree with each other by around
0.03 in MAE. Every one of them sits roughly **0.4 above the floor**. Write two
or three sentences on what that says about how much of this assignment's
argument — and how much of the literature's argument about splitting
strategies — is being conducted inside the error bars. Connect it to Task
4(b).

**(d)** Finally: **"What fraction of Analog Set 2's scaffolds were already
seen in training?"** Compute it. Then notice that this question has more than
one defensible answer depending on what you count — and report **both the
number and your denominator.** Full credit requires the denominator.

> **Canvas (bonus):** the fraction of training scaffolds that are singletons;
> the fold-to-fold standard deviation of your random-split cross-validation;
> and a yes/no — **is the gap between the two splits larger than that
> standard deviation?** The gap itself is not a Canvas field, because it is
> not stable enough to be one; that instability is the finding. The
> scaffold-overlap figure from (d) is graded on your written answer, not as a
> number.
