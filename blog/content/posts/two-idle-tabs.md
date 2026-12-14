---
title: "Two idle tabs and a five-second wait"
date: '2026-12-13'
draft: true
description: "How two quiet connections occupied an entire Pounce server, and why a suspiciously fast benchmark made me count the replies."
tags: [pounce, python, free-threading]
params:
  author: lbliii
---

Open a connection. Open another. Do absolutely nothing.

Now ask for a page from a third connection.

Five seconds.

That's a particularly economical load test. I had two synchronous workers in Pounce, a free-threaded build of Python, and two clients with nothing to say. The server was fully booked.

## The courtesy of waiting

HTTP lets a browser keep a connection open in case it needs something else. That's useful. A page usually comes with a small entourage of stylesheets, fonts, and images.

My worker finished the response and politely waited for the next request on that connection. While it waited, it couldn't pick up the third reader's page.

I tried parking the connections that had already received a response. That fixed one version of the problem. A browser can also open a connection *before* it has a request ready. Two of those and I was back where I started.

The worker now keeps track of quiet sockets and lets the operating system tell it when one has something to say. A connection with bytes already buffered stays with its reader. There's a distinction between a client that's quiet and a client whose next request is already sitting in memory.

In the same small local test, the third reader went from about five seconds to a fraction of a millisecond. That was a very specific wait I'd removed. A busy site has plenty of other ways to make you wait.

## My fastest result was terrible

The next experiment mixed cheap requests, expensive HTML, large responses, and streams. I wanted to see what happened when I moved expensive rendering off the loop responsible for keeping the connections moving.

On regular traffic, the slow end of the short requests went from 11.42 ms inline to 1.60 ms with a normal synchronous handler. A shared pool with a limit on outstanding work brought it to 1.51 ms. Those are local 99th-percentile times measured from when each request was supposed to start.

Then I gave the pool four slots and sent an uneven burst. The HTML timings looked lovely.

Of 240 page requests, 160 got a 503.

A server can improve the latency of its successful replies quite a bit by declining to serve you.

## What I kept

The connection fix went into Pounce. The bounded pool lives in an [example](https://github.com/lbliii/pounce/blob/main/examples/bounded_render.py). It helped under some kinds of pressure and used more CPU under others. I'd start these apps with explicit async workers and measure the expensive handlers separately.

My favorite test from this round is still the one where the first two clients do nothing. I can explain it to anyone with a browser.

[Read the worker changes](https://github.com/lbliii/pounce/pull/355) · [Next, an edit that stayed the same size](/posts/same-size-edit/)
