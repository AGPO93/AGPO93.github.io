---
title: "Unannounced Colony Simulator"
card_title: "Unannounced Colony Simulator"
company: Lost Boys Interactive
order: 4
role: Gameplay Engineer
genre: Colony Simulator
dates: January 2023 to January 2024
note: Mass layoffs
location: Madison, WI, United States [Remote]
cover: /images/lostboys.jpg
cover_alt: Lost Boys Interactive logo
media: {type: image, src: /images/lostboys.jpg, alt: Lost Boys Interactive logo}
tags: [C++, Unreal Engine 5]
highlights: [Built squad system, Built settlements system, Integrated LLM dialogue]
skills: [C++, Unreal Engine 5, Lua, Gameplay Systems, AI Systems, LLM Integration]
---
This was one of the best places I've worked. I was on a mid-size team of about 20, with design, art and production, building one of the studio's own IPs. My time there was cut short, but I gained a lot of valuable experience.

I worked on gameplay and AI, and extended our debug tools so we could test specific scenarios, such as spawning enemies one at a time or in bulk. Much of my focus was on letting designers build content with my systems, so I made them fully data-driven and exposed them to our Lua layer for scripting. I also did experimental work and prototyping, such as integrating LLM-generated text into our dialogue systems.

### Squads and settlements

Two of the colony systems I built in C++:

* **Squads:** the player could command a group of colonists at once. I built a squad manager to coordinate them, so the group logic could grow over time, and updated the UI to show who was in each squad.
* **Settlements:** the player could build one to claim part of the map as a base that buffed or debuffed the colonists inside it. Designers set up and tuned each settlement in data, with no code changes.
