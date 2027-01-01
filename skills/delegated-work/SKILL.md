---
name: delegated-work
description: Keep delegated agents from stalling unnoticed. Use before launching, resuming, or messaging a delegate (T3 `delegate_task`, `t3_thread_send`, another machine's agent), when a delegate fails on a rate or usage limit, and before telling the user that a delegate is running or waiting.
---

# Delegated work

You own every delegate until it reports a result or you cancel it. A launch call that succeeds only means the request was queued. A delegate is **live** when its own thread shows a start time and at least one item the agent produced: reasoning, a message, or a command. Your prompt and "workspace ready" do not count.

The start-up check (step 2) and the one late check (step 3) are the user's standing request. Do both even where the harness advises against polling or scheduling: that advice is about checks nobody asked for.

The `t3_*` tools, `delegate_task` and `schedule_task` below are for delegates that T3 runs. For any other delegate, make the same checks with what its harness offers.

## 1. Brief

Name the mode from the `work-mode` skill in the brief, with the checks it asks for: a child cannot see which one you are in.

Write the brief so the child never needs to ask. Grant every permission the work needs (dependencies at exact versions, pushes, PRs), say which decisions are the child's own, state the expected duration, and tell it to commit in small steps and to end with a report that names any blocker and the exact question.

## 2. Prove it is live

Do this in the same turn as every launch and resume:

1. Launch everything that is ready first. Then wait once, up to 3 minutes, and read each new thread once (`view: activity`, `limit: 3`, small `maxCharsPerItem`).
2. For a message to a thread that was live within the last hour, the accepted send is enough; the late check covers the rest.
3. Not live after 3 minutes: it is stalled. Go to step 4 now.

A run queued behind another turn of the same thread is proven by the turn in front of it. Done when each delegate that needed this check is live or being handled as stalled.

## 3. Set one late check

A child that finishes, fails or is cancelled wakes your thread by itself. A stalled child, or one with an open question, sends nothing. Every wake-up reloads your whole conversation, so spend one on that risk, not a series:

1. Before ending the turn, create one check for all your live delegates: `schedule_task` with a `once` schedule and `bindToCurrentThread: true`, at twice the longest expected duration in the briefs and at least 2 hours away. Its prompt lists each delegate's thread, environment and task id, and says to run this step. A new launch moves this check; it does not add a second one.
2. When it fires, read every delegate's latest activity and its `pendingRequestCount` in the thread itself; status summaries hide open questions and approvals. `t3_pending_request` shows a question's text. Working normally: set one more `once` check, twice as far away as the last. No activity, and no command that explains the silence: go to step 4.
3. When the last delegate finishes or is cancelled, delete the check with `delete_scheduled_task`.

Done when exactly one check is pending while any delegate is live, and none afterwards.

## 4. Unblock a stall

Find the cause in the same turn:

| What you see | Cause | Do |
| --- | --- | --- |
| A pending question | The child is waiting for an answer | Answer within your authority, pass the rest to the user |
| A pending approval | The child is waiting for permission | Pass it to the user, with the exact action. It is theirs to give |
| Failed on a rate or usage limit | Quota | Read the live quota at its source. If another allowed account or model has room, resume there. Otherwise move the late check to the reset time |
| `starting` or `queued`, no start time, no agent process | The orchestrator is holding the run | See below |
| Started, then silent | A hung command or a dead process | Read the last item, check the process, then resume or replace |

**Held runs.** After a limit error, T3 holds every new run on that account until the reset time in the error, in memory, even if quota comes back earlier. New sends join the same queue, so sending again does not help. Confirm it: the model answers a direct one-word prompt on that machine while the run has no process. Then cancel the held runs, release the hold the way the project documents, and send the work again as in step 2.

When the release needs the user's approval, cancel the held runs first, so nothing appears to be running, then ask once for the exact action. Continue with everything that does not depend on it.

Done when the delegate is live, or is cancelled and the user knows why.

## 5. Report

Say "running" only for a delegate you saw live in this turn, and give the time of its last activity. Otherwise say what you know: sent, queued, held, stalled, or cancelled.
