---
title: "IGI: Origins"
card_title: "IGI: Origins"
company: Antimatter Games
order: 5
role: Intermediate Programmer
genre: Stealth FPS
dates: July 2021 to January 2023
note: Studio shutdown
location: Truro, Cornwall, United Kingdom [Hybrid]
cover: /images/igi-origins.jpg
cover_alt: "IGI: Origins key art"
media: {type: video, src: "https://www.youtube.com/watch?v=jOtCTlEfFLg&t=6s", poster: /images/igi-origins.jpg, title: "IGI Origins video", caption: "Gameplay reveal · 2:21"}
tags: [C++, Unreal Engine 4 & 5]
highlights: [Led AI task force, Owned AI systems, Built cover and squad AI]
skills: [C++, Unreal Engine 4 & 5, Unreal Insights, Gameplay Systems, AI Systems, Utility AI, Environment Query System, Perception System, Cover System, Squad AI]
---
I've always been drawn to game AI. When I joined the studio, our AI was still early, with a lot left to build and no one who owned it, so I took it on. The game's decisions ran on a large utility AI system from a co-development partner whose support had already ended. I spent a lot of my time reverse-engineering it, and became the only engineer who could extend it to meet design goals.

I also led an AI task force of four programmers. I planned and delegated the work, reviewed every contribution and mentored our two juniors. I was the studio's main point of contact for AI. I kept project leadership updated on progress and risks, and wrote our technical documentation.

### Detection that feels fair

The hardest part of stealth AI was balancing realism and fun: an NPC that should see you but doesn't breaks immersion as badly as one that spots you when it shouldn't.

* **Tuning with design:** lighting was a cornerstone of our game and changed how well NPCs could see the player. I worked closely with our technical designer to find the sweet spots, playtesting together and keeping feedback loops short.
* **Alertness model:** NPCs move between idle, suspicious, alert and combat, driven by an alert value fed by sight, hearing and damage. Each stimulus is weighted, so a footstep raises it less than a gunshot.
* **Conditional sounds:** I worked on a system that processes a sound differently depending on conditions, so a distant gunshot is quieter but still reads as a gunshot. It let designers author more complex reactions.

### Cover and squads

I built the first versions of how enemies take cover and fight as a squad.

* **Cover system:** built on Unreal's Environment Query System (EQS). NPCs query for cover, scoring candidate spots on factors such as the target's location and direction and whether the cover's height lets them shoot from it, and skipping spots a squadmate has already taken.
* **Squad tactics:** push, grenade-and-push and flank, with each NPC in a squad taking its own role instead of everyone doing the same thing.
