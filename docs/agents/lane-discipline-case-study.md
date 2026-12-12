# Turning a selected workflow into a check

An importer can pass its happy-path test and still overwrite a newer edit.
Suppose it stages a value of 10, a live writer changes the target to 12,
and the importer resumes. The important question is which value wins and
how an operator can tell. A list of selected SQL, migration and test guides
leaves that question open.

## Required agreement

After reading this case, tell the user which risk you will test, what evidence
would settle it and which missing evidence would limit your conclusion.
Use the actual task. For this example, a suitable commitment is “I’ll check
whether a resumed import preserves a newer write and whether validation
reports the skipped row. Without a concurrent-write test I’ll leave the
runtime guarantee unverified.”

## Apply the lesson

1. Trace one record through staging, mutation, validation, repair and retry.
   Identify the authoritative version at each step. Find the predicate that
   enforces it at write time. A check made only during staging can go stale.
2. Choose a counterexample for each applicable rule. If newer writes win,
   interleave the edit between staging and apply. Check the stored value,
   affected count and recorded reason for skipping the write.
3. Verify that validation can still see the difference. Reusing the write
   filter in the comparison can hide precisely the rows the operator needs.
4. Interrupt after a committed batch but before its checkpoint. Show how
   retry avoids double application and how the next phase detects incomplete
   work. Keep the evidence it consumes until that phase and rollback expire.

For another domain, use its own boundary, such as a permission changing
between a queued request and execution. Record the expected result before
running the check. If the contract leaves the winner undecided, resolve that
decision before implementing a conflict rule. A reviewer should be able to
follow the example from the entry point to the observable result.
