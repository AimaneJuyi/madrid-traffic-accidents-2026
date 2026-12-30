# Copilot-mode proposals

This document consolidates the next three exploration ideas recommended after reviewing the verified findings and report artifacts in `findings/` and `reports/`.

The previous evidence already establishes the main descriptive patterns for bicycle-involved accidents in Madrid: distinct hour, weekday, and month profiles; district concentration; weather and accident-type differences; age/sex profiles; severity contrasts; and spatial density patterns. The remaining gaps are mainly about context, exposure, and the conditions under which bicycle risk becomes more severe.

No analysis has been executed for these proposals. They are deliberately framed as next-step, approval-required investigations in line with the project protocols.

## PROP-001 — Exposure-adjusted district and hour risk patterns
Priority: High
- Question: Are bicycle accidents genuinely concentrated in certain districts and hours, or do the observed patterns simply reflect different levels of cycling activity or motor-vehicle exposure across the city?
- Motivation / evidence: The current outputs show that bicycle-involved accidents peak at specific hours and are concentrated in some districts, but they do not normalize for exposure. In descriptive terms, the counts and percentages reflect the underlying population and movement patterns, not necessarily relative risk.
- Variables: `distrito`, `cod_distrito`, `hora`, `fecha`, `num_expediente`, `is_bicycle_accident`, `is_cyclist`; if an exposure proxy exists later, it should be attached to the same district/time granularity. If no direct exposure measure is available, the analysis must explicitly remain descriptive rather than inferential.
- Method / visualization: a faceted heatmap of bicycle-accident share by district and hour, supported by a companion panel showing absolute counts by district and hour. A district-level ranked bar chart could show bicycle share per district, while a time-of-day line chart could show bicycle share relative to all accidents within each district. Use a consistent denominator and annotate the number of reports used in each cell.
- What it could reveal: Whether the apparently central-district concentration is actually due to traffic volume, cyclist activity, or a genuine risk concentration. It would also show whether the temporal peak is consistent across districts or concentrated in specific urban cores.
- Limitation: Without a direct measure of cyclist exposure, this remains an exposure-aware comparison rather than a true risk model. District-level rates may still be driven by unobserved traffic mix and infrastructure differences.

## PROP-002 — Injury severity by accident context and rider profile
Priority: High
- Question: Under which accident contexts and rider profiles are injuries most severe among bicycle-involved accidents?
- Motivation / evidence: Severity comparisons already show a different distribution between bicycle-involved and other accidents, but the current evidence does not yet show which contexts drive the severity pattern. The project has already identified strong differences in accident type and weather, and the dataset includes role, sex, and age-range fields needed for a more granular read.
- Variables: `lesividad`, `cod_lesividad`, `tipo_accidente`, `estado_meteorológico`, `tipo_persona`, `sexo`, `rango_edad`, `is_cyclist`, `is_bicycle_accident`.
- Method / visualization: a grouped stacked bar chart of severity categories by accident type, with a second faceted view by weather condition or rider role. A heatmap of severity category shares by accident type and age range would help identify concentrated severe outcomes. Use non-missing denominators and show the missingness share separately.
- What it could reveal: Whether reported severe injuries are concentrated in `Caída` events, bad weather, or specific rider segments such as older men or pedestrians with bicycle involvement. It would also clarify whether the observed differences are driven by context or by basic demographic composition.
- Limitation: Small numbers in some subgroups can make interpretation unstable, and missing severity reporting remains non-negligible, especially in the comparison group. The analysis must prevent over-interpretation from sparse cells.

## PROP-003 — Hour-by-district and day-of-week hotspot interaction
Priority: Medium
- Question: Are the bicycle-accident hotspots specific to particular hours or weekdays within selected districts, rather than being spread uniformly over the city?
- Motivation / evidence: Temporal patterns and district-level concentration are already known separately, but not their interaction. The existing location-density maps show spatial clustering, yet they do not reveal whether the concentration is stronger during certain times or days in the most affected areas.
- Variables: `distrito`, `cod_distrito`, `fecha`, `hora`, `weekday`, `num_expediente`, `is_bicycle_accident`, `coordenada_x_utm`, `coordenada_y_utm`.
- Method / visualization: a small-multiple map or faceted geo panel by time block (for example morning, midday, evening, night) and weekday, with the same city bounds and a shared density scale. A companion day-by-hour heatmap for the top districts would summarize the interaction more compactly. This should be produced as a density or observed-count panel, not as a raw unnormalized hotspot claim.
- What it could reveal: Whether the most bicycle-involved accidents cluster in a few central districts around commuter hours, or whether the pattern is more diffuse across multiple districts and times. It would provide a more actionable view for risk communication and urban planning.
- Limitation: The project lacks a cyclist exposure surface and the dataset is partial for 2026. The map is descriptive rather than predictive, and the same accident report may still contribute multiple person rows, so the unit must remain explicit in the graphic caption.

## Recommended overall priority order
1. PROP-001 — because the current descriptive patterns need an exposure-aware interpretation before any practical recommendation is made.
2. PROP-002 — because severity is central to the public-safety narrative and the current findings suggest that context matters.
3. PROP-003 — because it turns the existing district and temporal evidence into a more actionable spatiotemporal view without adding external datasets.

These three proposals remain within the project scope and the available data, and each can be executed with reproducible scripts and visualizations once the student approves them.
