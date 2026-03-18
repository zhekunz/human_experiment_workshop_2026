# human_experiment_workshop_2026
everything for the course
Homework 2

Here is the assignment for next Thursday. By request from a student, it will be due at 1 pm (rather than at noon as before).

1. Calculate the BPM for each participant in each condition for the two experiments, like you did in the previous homework, but first remove participant(s) that don't seem to have a regular heartbeat (problems with measurement), and before searching for the maximum of the power spectrum apply a gaussian filter to smooth it (using the scipy.ndimage.gaussian_filter function) like I did in class. Play around with different values of the sigma parameter until you find one that's sufficient but not too drastic.
2. Create a visualization of the data, like I did in class. Each participant's data should be two points whose vertical coordinate is the BPM in each each condition, and that are connected by a line. Also plot the means.
3. Perform a one-sided (because we have hypotheses about which condition should yield higher BPM), paired (because the two conditions come from the same participant) t test to compare the mean BPMs between the two conditions of each experiment. What have you learned and what do you conclude?
4. Perform a nonparametric bootstrap test to compare the mean BPMs in two condition in each experiment.
    - Read up about the bootstrap, a general methodology for null-hypothesis testing. The general philosophy: what you would like to do is sample the entire human population. But you can't do that. The next-best thing is to create artificial populations, by resampling from your existing participant population.
    - To perform one bootstrap resample:
      - Take the set of your participants and randomly sample participants, with replacement, from this set until you get a set of the same size. For example, if you have 10 participants, numbered 0, ..., 9, an example of a bootstrap resample is 2, 6, 8, 8, 3, 8, 6, 5, 2, 8. Thus, each original participant may appear 0, 1, 2, ... times in the bootstrap resample.
      - This is your new bootstrap population. Use the BPMs that you've already calculated for the original participants to calculate new mean BPMs in the two conditions.
      - Calculate the difference of the BPMs.
    - Perform a lot of bootstrap resamples, like 1000 or 10,000 or 1,000,000, depending on how fast you computer is and how efficiently you program it. Each time you get a difference between mean BPMs in the two conditions. You're interested in the distribution of this difference.
    - Plot the distribution of the differences that you obtain using a histogram.
    - Calculate a probability of the null hypothesis. For example in the video experiment we predicted that the mean BPM should be higher in the "move" condition that in the "rest" condition. In other words, the difference between move and rest BPMs should be positive. The probability of the null hypothesis here would be the fraction of bootstrap resamples where the difference is negative.