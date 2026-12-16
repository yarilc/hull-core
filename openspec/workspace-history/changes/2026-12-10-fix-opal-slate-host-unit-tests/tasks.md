# Tasks

Run the local commands from the corresponding wrapper checkout with `HULL_TEST_TMPDIR` set to a private executable directory outside the checkout.

## 1. Slate wrapper tests

- [x] 1.1 Update `hull-slate/tests/test_wrapper.py` to require `notmpcopyup` in the exact `/hull-home` tmpfs argument. Preserve the `/tmp` assertion and verify the full `test_wrapper.py` module with `python3 -B -m unittest discover -s tests -p test_wrapper.py -v` on a supported Linux test host.
- [x] 1.2 Update the help heading in `hull-slate/tests/test_setup_wrapper.py` to `Session options:`. Preserve the setup and qualification dispatch checks and verify the module with `python3 -B -m unittest discover -s tests -p test_setup_wrapper.py -v`.
- [x] 1.3 Record the commands, results, and any sandbox limits in `hull-slate/docs/validation.md`. Check that the record covers both stale assertions and identifies pending evidence separately.

## 2. Opal provider tests

- [x] 2.1 Update `FAKE_PLATFORM.arch` in `hull-opal/tests/test_wrapper.py` to use `os.uname().machine`. Verify that `test_account_profile_is_exact_and_carries_no_credentials` passes on a socket-capable x64 Linux host with the existing credential-free fixture.
- [x] 2.2 Move both provider YOLO probes into their test cases and use a unique temporary directory in the fixture's test storage for each probe. Run `python3 -B -m unittest discover -s tests -p test_wrapper.py -v` twice from the same directory on a socket-capable x64 Linux host. Verify both YOLO cases execute and pass in each run, and verify that the probe leaves no socket in the checkout.
- [x] 2.3 Record the commands, results, and any sandbox limits in `hull-opal/docs/validation.md`. Check that the record identifies the host architecture and shows the outcome for the account case and both YOLO cases.

## 3. Integration verification

- [x] 3.1 In both repositories, run `git diff --check` and `python3 -B -m unittest discover -s tests -p test_reference_copy.py -v`. Verify both manifests still select `hull-ref-14` and check the shared files against the sibling reference checkout.
- [ ] 3.2 Once the candidate commits are available on GitHub through the normal publication workflow, verify the `verify` job for each exact commit. Confirm that Slate reaches and passes `setup_wrapper`, Opal's wrapper suite passes with both provider YOLO cases exercised, and both release packaging dry-runs pass. Record the run links and outcomes in the two validation records, and keep hosted verification pending while a candidate run is unavailable.
