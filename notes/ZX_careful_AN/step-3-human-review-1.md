General: 
 - important quantities, definitions, etc should appear where they are needed, not all together at the beginning of the section. For example, the definitions of the purity and efficiency should appear right before the discussion of the purity and efficiency of various selections, and similarly the defintions of the denominators should appear exactly where they are needed, etc.  The cutflow selection items should be described in the section that needs them. 
> **Reply:** Done. The method section now only holds production and weights. The denominators, efficiency/purity and boson-jet definition, the nominal selection and the failure categories are defined in the nominal-selection subsection; the cut-flow steps, the extra-jet veto definition and the scans in the cut-flow subsection; the estimators and residuals at the start of the resolution subsection.
 - The denominators should also be given better descriptive names than just "D0, D1, D2" so that the text is easy to read and understand.
> **Reply:** Done: D0 is the "generator-accepted events" and D1 the "reco-dilepton events"; D2 is no longer used.
 - Quoting efficiencies/purities w.r.t. D1 is clearly not useful because of the strong pT-dependence. I think we need to quote numbers everywhere in pT, and/or above pT some higher pT thresholds. 
> **Reply:** Done, in exclusive generator-boson-pT bins 200-300, 300-400, 400-600, >600 GeV (your choice). Every efficiency/purity in text and tables is per bin; the all-variant tables at the end are for 300-600 GeV (my choice, a single band to keep them readable; say if you want another).
 - If 100% of the information in a table also appears in a plot, the table is usually not needed
> **Reply:** Removed the failure-category, sequential and exclusive cut-flow tables (all in figures: Fig. 25, 26, 27). The resolution tables are kept: their 200-300/300-400/400-600 GeV bins differ from the plot bins and give the numbers quoted in the text; tell me if you want them dropped too.

Table 36: This table has several problems:
 - It's not clear what any of the quantities are 
 - Its way too small to justify a landscape page to itself
> **Reply:** Replaced by a portrait table (Table 36) of efficiency (and reco purity) in the four pT bins for reco and gen jets; its caption defines every column. The acceptance fractions are no longer quoted.

Cutflow and Scans: This is the most important piece of the step 3 study. Figure 26 needs to be replaced by a set of figures like Fig 23 (ie efficiencies and purities as a function of generator boson pT), with different curves representing different parameter choices and/or steps in the cutflow. 
> **Reply:** Done: Fig. 26 (cut flow), Fig. 27 (exclusive), and Figs. 28-33 (jet pT threshold, Delta phi, asymmetry, extra-jet veto, soft-drop mass window, tau21/N2): efficiency (top) and purity (bottom) vs generator boson pT, columns ZZ, WZ, ZH->bb, ggZH->bb, one curve per setting. The remaining variants (eta, selector, ID, cleaning, JEC, matching, ...) are in the all-variant tables for 300-600 GeV and in the text per pT bin.

pT resolution:
 - what is the "combined estimator"? How does it work?
> **Reply:** Now defined at the start of the resolution subsection: inverse-variance mean of the jet and pT(ll) with weights from the half-widths of the two residuals in the same generator-pT bin. Those widths come from generator information, so it is an attainable-resolution benchmark, not a measurement.
 - How does the "Jet + ISR" estimator work, and why is not in the plots?
> **Reply:** Defined there too: magnitude of the vector sum of the boson jet and all extra AK4 jets (those of the extra-jet veto), a test of whether adding ISR jets restores the balance with the Z. It was only in the tables; it is now a curve in Figs. 34 and 35. It widens the residual (0.15-0.16 against 0.08-0.10), because the extra jets are not all radiation recoiling against the boson.

Mass resolution:
 - The figures are in the wrong order --- they should appear in the same order as the text (ie the mass residual figure should be before the direction residual figure)
> **Reply:** Done: the mass figure and table now come right after the mass paragraph (Fig. 36), before the direction one (Fig. 37).

 
