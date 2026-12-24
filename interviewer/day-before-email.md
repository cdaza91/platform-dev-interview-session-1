# Email to send the day before

Subject: Setup for tomorrow's technical session

Hi {{candidate_name}},

Tomorrow's session is hands-on. Please set up the starter repo today so we can use the time for the exercise.

Repo: {{part_b_clone_url}}

Please:

1. Clone the repo and open `part-b/README.md`.
2. Create a virtualenv, install `part-b/requirements.txt`, and run `python -m pytest part-b/tests -v`.
3. Confirm the tests pass.
4. Have your usual AI coding tool ready. You may use any tool. We will ask you to share your screen.

You do not need AWS credentials. The exercise runs locally.

If setup fails, reply to this email and we will use a fallback environment.

Thanks,
{{interviewer_name}}
