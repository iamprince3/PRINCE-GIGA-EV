# PRINCE GIGA EV — Intelligent Electric Vehicle Manufacturing Campus

**Prince Kumar | Sandip University | v1.0 | 27 December 2026**

Source: https://github.com/iamprince3/PRINCE-GIGA-EV — commit `8f320e76c050cb496f717bc9f8092dd86a447557`

## 1. Project metadata
Target: Blender 5.3.1; no PLC target

## 2. Executive summary
Visualize the major manufacturing zones of a conceptual EV factory and coordinate the illustrative animations of transport equipment, robot bays, battery assembly and safety-zoned spaces.

A self-contained native .blend assembles original geometry, named collections, camera viewpoints and time-based animation. The model shows EV body marriage, battery module/BMS/cooling concept, conveyors, warehouse, office, AMR routes, solar canopy, transformers and BESS.

> **Recorded evidence:** Native reopen PASS; 7,414 persisted objects, 154 persisted actions, eight robot rigs and 14 feature checks. 2,880 sampled AMR positions; 217 chosen obstacle envelopes; zero sampled overlaps and minimum clearance about 0.325 m.

> **Scope:** Conceptual geometry only. No real factory deployment, PLC, hardware tests, certified robot safety, electrical ratings or structural compliance. Sampled overlap checks are not swept-volume collision qualification.

## 3. Software & PC environment
| Dependency | Requirement |
| --- | --- |
| Application | Blender 5.3.1 or compatible; self-contained MASTER |
| Repository | Git or extract GitHub ZIP |
| Dependencies | No linked textures, paid add-ons or physical connection required |
| Hardware | Graphics-capable PC; no certified sizing/ratings |
| Timeline | 720 frames at 24 fps; roughly 30 s native choreography |

## 4. System architecture and BOM

```mermaid
flowchart LR
  N0["Original geometry"] --> N1
  N1["Named Blender collections"] --> N2
  N2["Keyframe choreography"] --> N3
  N3["Camera views and QA"]
```

| Component | Specification | Qty |
| --- | --- | --- |
| Native model | MASTER.blend | 1 |
| Virtual robotic chains | Six axes per chain | 8 |
| Virtual AMRs | 0.85 m/s on marked route | 4 |
| Modeled workers | Generic PPE figures | 4 |
| Concept transformers | Oil-style models; no rating | 2 |

No IP address, PG/PC interface, PROFINET, Modbus or physical PLC connection. Model is entirely local.

## 5. I/O and tags
| Address | Tag | Type | Meaning |
| --- | --- | --- | --- |
| Scene | frame_current | frame | Timeline cursor |
| AMR geometry | route length | m | 59.683 documented route |
| AMR animation | nominal speed | m/s | 0.85 |
| QA sampling | minimum clearance | m | 0.325 sampled body-envelope gap |
| QA sampling | persisted objects/actions | counts | 7,414 / 154 |

## 6. Sequence
1. Open the MASTER scene; reveal or hide the roof/facade collections as desired.
2. Switch to active camera or orbit around the workspace.
3. Play the keyframed 720-frame choreography and inspect AMR, worker and articulated robot models.
4. Inspect battery pack and marriage fixture from the relevant scene views.
5. Validate geometry and preserve the revision and verification results; render stills for illustrative review.

Preview / camera / interior and exterior collection visibility; no Auto/Manual PLC modes.

## 7. Program structure
| Layer | Responsibility |
| --- | --- |
| PRINCE_GIGA_EV_MASTER.blend | Authoritative editable scene |
| Scripts/Build_PRINCE_GIGA_EV_V5.py | Historical geometry construction stage |
| Scripts/Consolidate_MASTER.py | Consolidation of stage artifacts |
| Scripts/Verify_MASTER_Refinement.py | Geometry and feature checks |
| Evidence/Native_Concept_Verification.json | Recorded native verification |
| Renders/ | Genuine Blender stills; retained earlier subsystems marked |

## 8. Key logic
### Route sample checks
The analytic one-way path measures 59.683 m. Recorded samples cover 2,880 AMR positions and 217 selected static obstacle AABB envelopes. A minimum reported clearance of 0.325 m supports only the sampled geometric check.

### Animation persistence
Native reopen verifies 7,414 objects, 154 saved actions, retained eight robot chains, 14 feature checks and 120 worker sampling frames. The report distinguishes persisted actions from intermediate verification count 174.

### Electrical concept
Transformer, BESS, PV canopy and BMS/cooling geometry establish visualization only. No electrical network, protection, power-flow or physical manufacturing logic is implemented.

## 9. Safety / alarms
| Condition | Cause | Action |
| --- | --- | --- |
| Missing dependency | Scene not opening or Blender mismatch | Use documented Blender version and verify hash |
| Unexpected collision | Outside documented sampled scope | Pause, inspect trajectory; do not infer safety certification |
| Model appears enclosed | Optional roof/facade visible | Use Outliner collection toggles |

## 10. Commissioning
1. Clone the repository or extract GitHub ZIP into a new folder.
2. Compare the MASTER SHA256 to SHA256_MANIFEST.json; recorded native file hash begins f2640b989aed82d3.
3. Open PRINCE_GIGA_EV_MASTER.blend in Blender 5.3.1.
4. Press Space for play and Numpad 0 for active camera. Middle drag orbits; Shift + middle drag pans.
5. Toggle optional collections, inspect geometry and preserve the model. Save As a fresh copy before editing.
6. For validation, consult the original QA JSON. Historical scripts depend on unpublished stage files; not an exact clean rebuild guarantee.

## 11. Troubleshooting
| Issue | Response |
| --- | --- |
| Missing historical checkpoint | Use native MASTER rather than trying to execute every stage script. |
| Dark or occluded viewport | Choose a review camera, hide roof/facade collection and adjust viewport shading without altering source. |
| Animation seems incomplete | Review 720 frames at 24 fps; not a validated manufacturing cycle. |
| Cinematic not in repository | Use only published stills; original local film is separate. |

## 12. HMI / evidence and conclusion
The MASTER is a reproducible, editable geometry deliverable with native reopen evidence. Future study could develop engineering dimensions, independent kinematic and collision analysis and a separate PLC simulation; these are not current verified capabilities.

![Actual native campus concept render](https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/Renders/01_Campus_Cutaway.jpg?raw=true)

![Actual retained battery subsystem render](https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/Renders/Retained_04_Battery_Pack.jpg?raw=true)

![Actual native AMR route render](https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/Renders/06_AMR_Route.jpg?raw=true)

![Actual retained robot conveyor render](https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/Renders/Retained_06_Robot_Conveyor.jpg?raw=true)

![Actual conceptual transformer render](https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/Renders/04_Transformer_Detail.jpg?raw=true)

![Actual warehouse zoning render](https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/Renders/05_Warehouse_Safety.jpg?raw=true)

Sources:
- https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/README.md
- https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/RESTORE.md
- https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/SHA256_MANIFEST.json
- https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/Evidence/Native_Concept_Verification.json
- https://github.com/iamprince3/PRINCE-GIGA-EV/blob/8f320e76c050cb496f717bc9f8092dd86a447557/Renders/