---
title: "Two idle tabs and a five-second wait"
date: '2026-12-14'
description: "Two silent connections kept a whole server busy. A second experiment showed how fast a server can look when it drops requests."
tags: [pounce, python, free-threading]
params:
  author: lbliii
---

Open a connection. Open another. Do absolutely nothing.

Now ask for a page from a third connection.

Five seconds.

When I stress-tested [Pounce](https://github.com/lbliii/pounce), my Python web server, I tested it against the real apps I wanted to run on it: a forum and a documentation site. One of the first questions was simple: what happens if a couple of readers just sit there?

With two synchronous workers and two quiet clients, the server was completely booked.

## Parking idle connections

Browsers routinely keep connections open in case they need another asset. With synchronous workers, each worker sat blocked on a quiet socket instead of serving the next incoming request.

```figure
title: What happens to a quiet connection now
steps:
  - [clock, No request yet, The worker parks the connection.]
  - [list, Bytes arrive, The operating system signals incoming data.]
  - [page, Handle the request, A worker reads the request and replies.]
```

At first I only parked connections that had already received a reply. A browser can also open a TCP connection before sending its *first* request. Two of those brought the five-second stall right back.

After covering both cases, the third request in that local test dropped from about five seconds to a fraction of a millisecond. If a worker already has request bytes in memory, it keeps reading them without parking.

## My fastest result was terrible

In a separate experiment, I moved expensive page rendering out of the way of short requests. On regular traffic, 99 out of 100 short requests finished within 11.42 ms when I rendered inline. A synchronous handler brought that down to 1.60 ms. A shared pool managed 1.51 ms. I started each clock when the request was due to go out, so a queue couldn't hide the wait.

Then I gave the pool four slots and sent an uneven burst.

```figure
title: What happened to 240 page requests
bars:
  - [Other replies, 80]
  - [Server busy (HTTP 503), 160]
note: "Two out of three requests got a 503. Timing only the pages that came back made this setup look wonderful."
```

The idle-connection fix went into Pounce. The bounded pool stayed as an example you can test against your own traffic.

In any load test, report the count of successful replies right next to the latency. It is remarkably easy to make a server look fast by letting it drop most of its work.

[Worker changes](https://github.com/lbliii/pounce/pull/355) · [The pool experiment](https://github.com/lbliii/pounce/blob/main/examples/bounded_render.py) · [Next, a three-letter edit](/posts/same-size-edit/)
