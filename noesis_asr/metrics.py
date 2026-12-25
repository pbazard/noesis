import re


def wer(reference, hypothesis):
    """Word edit distance divided by reference length, using one DP row."""
    def words(text):
        return re.findall(r"\w+(?:'\w+)*", text.casefold().replace("’", "'"))

    ref, hyp = words(reference), words(hypothesis)
    if not ref:
        raise ValueError("WER requires a nonempty reference transcript")
    previous = list(range(len(hyp) + 1))
    for i, a in enumerate(ref, 1):
        row = [i]
        for j, b in enumerate(hyp, 1):
            row.append(min(previous[j] + 1, row[-1] + 1,
                           previous[j - 1] + int(a != b)))
        previous = row
    return previous[-1] / len(ref)
