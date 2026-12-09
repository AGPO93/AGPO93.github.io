---
title: "Ashes of Creation"
card_title: "Ashes of Creation"
company: Intrepid Studios
order: 2
role: Gameplay Engineer
genre: MMORPG
dates: April 2024 to February 2026
note: Studio shutdown
location: San Diego, CA, United States [Remote]
cover: /images/ashes-of-creation.jpg
cover_alt: Ashes of Creation key art
media: {type: video, src: "https://www.youtube.com/watch?v=iGSoApuHbO0", title: "Ashes of Creation video", caption: "Early Access trailer: The Return to Verra · 1:30"}
tags: [C++, Unreal Engine 5]
highlights: [AAA MMORPG, Owned all NPC movement, Released on Steam Early Access]
skills: [C++, Unreal Engine 5, AI Systems, Gameplay Systems, Navigation, Pathfinding, 3D Math, Replication, Multi-Server Architectures, Unreal Insights, State Trees, Automated Testing, Debug Tooling]
---
I joined Intrepid's NPC team as it prepared Ashes of Creation for Alpha Two. I owned NPC movement: navmesh pathfinding, root motion and animation-driven movement. I also built custom State Tree tasks for NPC combat and movement, worked on the ability system and player movement, built internal tools, and did performance profiling and optimization.

### Owning NPC movement

When I first joined, NPCs getting stuck was one of the game's biggest problems, and players exploited it.

* **Movement layer:** one of my biggest undertakings, and a high-stakes change to make on a live game with thousands of daily players. Move requests came from several places and overrode each other, so I routed every request through one layer that validates the destination and accepts it only when it has a complete path. Combat, patrol and other systems still pick their own targets, on the navmesh or not, and the layer turns each one into a valid location. That cut the number of navmesh projections, made root causes much easier to find, and resolved a lot of stuck-NPC bugs.
* **Animation-driven movement:** I contributed heavily to a data-driven system that lets designers author different kinds of movement for player and NPC abilities, using anim notifies and notify states in montages. I made interrupted abilities cancel the movement and refund their costs, and extended the data designers work with.

    [video](https://www.youtube.com/watch?v=0wM39Wb6KW4&t=1285s "Animation-driven movement in action")

* **Recovery from invalid locations:** luring NPCs onto ground with no navmesh is a common MMO exploit, and one of the reasons our NPCs got stuck. I made NPCs reliably detect that state and recover from it: a lured NPC resets and, as a last resort, teleports home. I prototyped smoother recoveries too, but none was as reliable as the teleport, so protecting gameplay won over visual fidelity.

### No navmesh on the client, no collision on the server

To stay within the performance budget, the project ran NPCs without collision on the server and without navmesh on the client. That setup was behind many of the issues I worked on. The server was the authority, so gaps there broke gameplay; on the client they broke how NPCs looked.

* **Keeping NPC abilities on valid ground:** abilities that moved NPCs, toward a target location or with root motion, could carry them through walls, across gaps in the navmesh or into level geometry. I validated target locations against both navmesh and collision, so an ability aborts instead, added sweep tests so root motion can't cross navmesh gaps, and enabled server-side collision only for specific NPC abilities, within our performance limits. That also completely eliminated the root motion jitter in those abilities, which came from the client and server disagreeing on position.

### Tools

I enjoy building tools that make other developers faster, for debugging or just quality of life. Mine were used across the studio.

* **State Tree bulk editor:** applies changes to State Tree assets in bulk. With about 150 of them in the project, it saved designers a lot of time.
* **Debug visualization:** shows an NPC's state and navigation data in the game: the raw target location, the projected location and the path.

### Changing a live game safely

Ashes reached 20k+ daily players at peak and ran 24/7 after its Early Access launch, on a grid of servers that NPCs crossed constantly.

* **Safe rollouts:** every major change went in behind a CVar, off by default. QA could enable it for set periods, then it moved up one environment at a time until it became the default, and the CVar was removed only once we trusted the change.
* **Functional tests:** I wrote 30+, covering movement, abilities, targeting and server transfers. They caught many regressions, mostly from changes to the server transfer system, but also from navmesh and collision changes on the server and client. I also fixed NPC behavior that broke after a server transfer, such as NPCs losing their targets.
