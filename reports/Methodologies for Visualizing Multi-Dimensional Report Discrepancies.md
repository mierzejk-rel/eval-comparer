# **Comparative Methodologies for Visualizing Multi-Dimensional Report Discrepancies: A Study of Ratio and Ordinal Data Integration**

The contemporary landscape of automated data evaluation requires more than the static presentation of results; it demands a sophisticated comparative framework that can illuminate the nuances between two structurally identical datasets. When analyzing evaluation runs such as the "Grading Cag" system, the primary objective is to facilitate a seamless cognitive transition between disparate snapshots of performance.1 The provided HTML report structure for run 28d6de8d establishes a robust baseline using a five-tier ordinal classification system: "good," "acceptable," "partial," "poor," and "fail".1 However, the integration of missing ratio values—numerical magnitudes that provide the mathematical "why" behind the qualitative "what"—presents a unique design challenge.1 This study explores various methodologies for constructing a visually appealing, easy-to-use comparison report in HTML format, emphasizing advanced visualization techniques, interactive UX patterns, and the harmonization of ordinal rankings with ratio-driven precision.

## **Architectural Analysis of the Existing Evaluation Framework**

To design an effective comparison, one must first deconstruct the visual language of the source material. The "Grading Cag" report utilizes a containerized CSS architecture centered around the .section class, which provides a card-like aesthetic with rounded corners and subtle shadows to group related data points.1 The data representation relies heavily on the .stacked-bar-container and .bar-fill classes, which use relative percentage widths to communicate distribution.1  
The evaluation logic is encoded into specific CSS variables that define a semantic color palette. The color \--good (\#16a34a) and \--fail (\#dc2626) serve as the anchors of this spectrum.1 For comparison reports, these colors must be expanded to include delta states. For instance, a move from "poor" to "acceptable" is a positive trend, but if the underlying ratio value only improved by a marginal ![][image1], the visual weight of the change must be calibrated to avoid misleading the user.3

### **Structure of the Source Report Data Components**

| Component Class | Visual Purpose | Data Type | Potential Comparison Modification |
| :---- | :---- | :---- | :---- |
| .stacked-bar-segment | Part-to-whole distribution of results 1 | Ordinal/Categorical | Overlapping "ghost" bars for previous runs 5 |
| .result-badge | Granular status for individual items 1 | Ordinal | In-badge delta icons (arrows/percentage shifts) 6 |
| .priority | Highlighting critical use cases 1 | Metadata | Priority-only delta view to reduce noise 8 |
| .error-mode-count | Quantifying failure types 1 | Ratio (Count) | Sparklines showing error frequency over time 6 |

The presence of .expandable-content suggests a focus on progressive disclosure, which is a vital UX practice for handling the increased density of a comparison report.1 In the comparison version, this interactivity should be leveraged to hide stable data points and emphasize only those that have shifted between the two runs.8

## **Mathematical Foundations: Merging Ratio and Ordinal Dimensions**

The user’s intent to "pull up" ratio values alongside the existing ordinal data requires a deep understanding of measurement levels. Ordinal data allows for ranking and comparison (![][image2] or ![][image3]) but lacks equidistant intervals.11 Ratio data, however, possesses a true zero point and consistent spacing, enabling the calculation of percent growth and relative strength.13  
When these two types are compared, the ratio values act as the "ground truth." If a "priority use case" in run A has an ordinal status of "partial" and in run B it remains "partial," the ratio value might reveal a hidden decline from ![][image4] to ![][image5].2 A high-quality comparison report must surface these "stable but shifting" values to provide accurate decision support.15

### **Data Characterization for Comparison Logic**

| Data Type | Operations Permitted | Visual Encoding Strategy | Comparative Metric |
| :---- | :---- | :---- | :---- |
| **Ordinal** | Comparison, Ranking 14 | Color, Position, Dot Plots 16 | Rank Shift (![][image6]) |
| **Ratio** | Addition, Subtraction, Division 14 | Bar Length, Line Slopes 18 | Percentage Change (![][image7]) |

The relationship between these scales can be modeled as a function where the ordinal status is a discretized mapping of the continuous ratio. Effective UX design involves showing both: the "forest" (the ordinal state) and the "trees" (the underlying ratio).4

## **UX Modalities for Dual-Report Comparison**

The design of the comparison interface typically follows one of two primary structural paradigms: the side-by-side "split view" or the "unified delta view".7 Selecting the appropriate modality depends on whether the user needs to audit individual results or understand overall performance trends.15

### **The Side-by-Side (Split) Paradigm**

This modality places the two reports in adjacent columns, maintaining the integrity of each dataset. It is highly effective for expert users who need to perform a line-by-line validation of changes.22  
For the "Grading Cag" report, a split view would utilize a three-column CSS Grid layout. The leftmost column would contain fixed labels (e.g., the use case names), while the middle and right columns would house the data for Run A and Run B, respectively.24 To optimize this for HTML, the developer should implement synchronized scrolling.25 When a user scrolls through the "Priority Use Cases" section in the center pane, the corresponding section in the right pane must scroll in unison to prevent orientation loss.25  
However, the split view carries a high cognitive load, as it requires the human eye to travel horizontally across a large amount of visual "ink" to detect differences.27 To mitigate this, a "Difference Highlighting" layer should be added. Rows where the ordinal status has changed (e.g., from "partial" to "good") can be flagged with a background highlight similar to the existing .priority class in the report template.1

### **The Unified Delta (Integrated) Paradigm**

The unified view merges Run A and Run B into a single visual structure, prioritizing the *change* over the absolute state.7 In this approach, a single stacked bar might represent the delta between the two runs.  
Instead of showing two separate bars for each run, the UI could use a "ghost bar" technique. The current performance (Run B) is shown as a solid bar, while the previous performance (Run A) is shown as a semi-transparent outline or "notch" behind it.5 This allows the user to see immediately if they have surpassed or fallen short of the previous benchmark without needing to look at a second chart.5

## **Advanced Visualization Techniques for Ordinal Transitions**

One of the most critical aspects of comparing evaluation reports is tracking the "migration" of items between ordinal categories. If 20% of use cases moved from "fail" to "partial," this is a success story that a static table might bury.29

### **Slope Charts for Direct Rank Comparison**

A slope chart (or slopegraph) is a simplified line chart that connects two data points on parallel vertical axes.19 For the "Grading Cag" report, the left axis represents Run A and the right axis represents Run B. The vertical position on these axes is determined by the ordinal ranking (Good at the top, Fail at the bottom).32  
The slope of the connecting lines provides an immediate visual summary of progress:

* **Upward Slope:** Indicates improvement in the evaluation tier.19  
* **Downward Slope:** Indicates regression or performance degradation.19  
* **Horizontal Line:** Indicates stability in ranking.32

Slope charts are superior to grouped bar charts because they reduce visual clutter and emphasize the *direction* of change.19 They are particularly effective when comparing a limited number of "Priority Use Cases".1

### **Sankey and Alluvial Diagrams for Population Flow**

When the goal is to visualize the shift of a large population (e.g., all 88+ items identified in the PDF extraction), a Sankey diagram is the optimal choice.1 Sankey diagrams use variable-width bands to represent the volume of flow between stages.35  
In a report comparison context:

1. **Nodes (Left Side):** Represent the distribution of results in Run A (e.g., how many items were "Good," "Fail," etc.).35  
2. **Nodes (Right Side):** Represent the distribution in Run B.35  
3. **Flows:** The curved bands connecting the nodes show where the items from Run A moved to in Run B.29

A wide flow moving from "Fail" to "Partial" provides a powerful narrative of systematic improvement.29 Conversely, "leakage" where items move from "Acceptable" to "Poor" stands out as a clear bottleneck that requires intervention.29

## **Precision Ratio Visualization: The Bullet Graph**

As the tool "pulls up" missing ratio values, the standard bar chart in the report template may become insufficient for nuanced comparison. The bullet graph, pioneered by Stephen Few, is designed specifically to replace bulky gauges and thermometers while providing more contextual information in less space.28

### **Components of the Integrated Bullet Graph**

| Feature | Visual Representation | Data Mapping |
| :---- | :---- | :---- |
| **Primary Measure** | Dark center bar 28 | Current Ratio Value (Run B) |
| **Comparative Marker** | Vertical notch/line 28 | Previous Ratio Value (Run A) |
| **Qualitative Ranges** | Background color bands 28 | The 5-tier ordinal scale (Good-Fail) |
| **Target Line** | Optional secondary notch | The success threshold (e.g., ![][image8] ratio) |

The bullet graph allows the user to see the current ratio, the delta from the previous run, and the relationship to the ordinal status—all in a single horizontal element.28 This is an ideal replacement for the simple .bar-fill div in the existing report, as it transforms a 1D visual into a 3D information-dense component.1

## **Interactive UI Patterns for the Comparison Interface**

A visually appealing HTML report must be dynamic. The goal is to provide the user with control over the complexity of the data they are viewing.40

### **The "Difference Only" Toggle**

One of the most effective UX patterns for comparison is the "Show Only Differences" toggle.8 By hiding rows where both Run A and Run B have identical ratio and ordinal values, the report removes visual noise and allows the analyst to focus exclusively on what has changed.8 This is especially useful for the .results-table component, which can become overwhelming if it contains hundreds of identical rows.1

### **Hover-Driven Synchronicity**

Interactivity should be used to link the disparate visualization components. For example, hovering over a segment in the "Flow-State" Sankey diagram at the top of the report should automatically highlight the corresponding rows in the .results-table below.22 This creates a "dashboard feel" that encourages exploration and makes the report feel "easy to use and understand".8

### **Progressive Disclosure of Ratio Build-ups**

Waterfall charts can be integrated into the expandable sections of the report.1 If a ratio value has changed significantly, the user can click the .expand-btn to see a waterfall chart that breaks down the *drivers* of that change.1 This is particularly useful for complex evaluation metrics where the final ratio is a composite of multiple sub-scores.42

## **Color Theory and Semantic Consistency**

The use of color in a comparison report must be more rigorous than in a single-snapshot report. The core "Grading Cag" palette (green to red) is effective for status, but can be confusing when representing *change*.1

### **Diverging vs. Sequential Palettes**

* **Sequential Palettes:** Best for representing the intensity of a single run’s ratio values (e.g., light blue for low ratio, dark blue for high).44  
* **Diverging Palettes:** Best for representing the *delta*.45 A diverging palette anchors at a neutral midpoint (no change) and moves toward two distinct hues.7 For example, a palette that moves from neutral gray to vivid blue (positive delta) and vivid orange (negative delta) allows the user to scan a table and immediately see the outliers.7

### **Accessibility and Inclusive Visualization**

Following WCAG 2.1 standards is essential for professional reporting.47

1. **Double Encoding:** Never rely on color alone to signal a change.7 Pair color shifts with directional icons (▲/▼) or numerical labels.6  
2. **Monospace Ratios:** When displaying ratio values in tables, use a monospace font (such as the existing .doc-citation style) and right-align the columns.1 This ensures that decimal points align, making it significantly easier to scan and compare numerical magnitudes.50  
3. **Contrast Ratios:** Ensure that the white text on a .result-badge or .priority-badge meets the ![][image9] contrast requirement.1

## **Technical Implementation: HTML5 and CSS Layouts**

Constructing the comparison report requires a shift from the single-column .section layout to a multi-dimensional grid.1

### **The CSS Grid Blueprint for Comparisons**

To support a side-by-side view that remains responsive, the following CSS structure is recommended:

CSS

.comparison-container {  
  display: grid;  
  grid-template-columns: 250px 1fr 1fr 120px; /\* Label, Run A, Run B, Delta \*/  
  gap: 16px;  
  align-items: center;  
}

.delta-positive {  
  color: var(--good);  
  font-weight: bold;  
}

.delta-negative {  
  color: var(--fail);  
  font-weight: bold;  
}

This layout ensures that the labels remain consistent while the data columns for each run are clearly separated.24 By using grid-area names, developers can reposition elements for mobile views, stacking the reports vertically when screen real estate is limited.24

### **Responsive Adaptation**

When the viewport shrinks below ![][image10], the three-column view becomes cramped.1 The UX should switch to a "Card Stack" view where Run A and Run B data for a single use case are grouped into a single card with a clear "Delta Indicator" at the top.7 This prevents the user from having to scroll horizontally to see the comparison, which is a common point of friction in data-heavy mobile reports.55

## **Integration of Missing Ratio Values: A Dynamic Approach**

The user’s specific requirement regarding "missing ratio values" being "pulled up" suggests a two-phase data population process. The comparison report should be designed to handle "loading" or "empty" states gracefully.57

### **Placeholders and Skeleton Screens**

Before the ratio tool completes its data pull, the report should use skeleton screens—light grey blocks that mirror the shape of the final charts—to maintain layout stability.57 Once the data is pulled, the .bar-fill widths should animate from ![][image11] to their actual value, providing a subtle visual cue that the "ground truth" data has been integrated.6

### **Mapping Ratios to the Existing CSS Variables**

The existing CSS variables for ordinal status can be used to set thresholds for the newly pulled ratio data.1

| Ordinal Status | CSS Variable | Ratio Threshold Example |
| :---- | :---- | :---- |
| **Good** | \--good | ![][image12] |
| **Acceptable** | \--acceptable | ![][image13] |
| **Partial** | \--partial | ![][image14] |
| **Poor** | \--poor | ![][image15] |
| **Fail** | \--fail | ![][image16] |

By linking the ratio values to these variables, the comparison report maintains visual continuity with the original single-snapshot reports while adding the necessary precision.1

## **Scenario-Based Visualization Approaches: Three Strategic Ideas**

Based on the study of the source material and UX best practices, three distinct approaches are proposed for the final comparison report.

### **Idea 1: The "Dual-Layer" Integrated Dashboard**

This approach focuses on modifying the existing .stacked-bar-container into a comparative engine.1

* **The Technique:** Overlapping bars with "ghost" markers.28  
* **Visual Element:** Each use case row contains two stacked bars. The bottom bar is Run A (semi-transparent), and the top bar is Run B (fully opaque).  
* **Ratio Inclusion:** Small text overlays at the end of each segment show the numerical ratio.  
* **UX Practice:** A color-coded "Trend Icon" (Green Arrow Up or Red Arrow Down) is placed at the far right of the row to summarize the shift.6  
* **Impact:** This is the most "visually appealing" option as it creates a high-density, rich information layer that is instantly interpretable.20

### **Idea 2: The "Migration" Overview Report**

This approach prioritizes the high-level flow of data using a Sankey diagram at the top of the report.29

* **The Technique:** Alluvial population mapping.35  
* **Visual Element:** A large Sankey diagram that maps all 88+ test items from their Run A status categories to their Run B status categories.1  
* **Ratio Inclusion:** The width of the flows is determined by the *aggregated ratio scores* rather than just count.  
* **UX Practice:** Interactive nodes. Clicking on the "Fail to Good" flow automatically filters the detailed results table below to show only those specific items.8  
* **Impact:** Ideal for stakeholders who need a "birds-eye view" before diving into granular data.4

### **Idea 3: The "Forensic Audit" Split-Table**

This approach optimizes the .results-table for maximum precision and usability.1

* **The Technique:** Synchronized split-view with delta highlights.9  
* **Visual Element:** A table where each cell is divided diagonally (Run A on top, Run B on bottom) or placed in adjacent columns with a clear vertical divider.51  
* **Ratio Inclusion:** Both numerical values are shown in a monospace font, with the delta highlighted in a contrasting color.7  
* **UX Practice:** Sticky headers and a "Show Only Discrepancies" toggle.9  
* **Impact:** This is the "easiest to understand" for analysts who are looking for specific regressions in the data.15

## **Conclusion and Strategic Implementation Roadmap**

The production of an HTML comparison report for the "Grading Cag" evaluation system requires a careful balance of qualitative ordinal tracking and quantitative ratio precision.15 By moving beyond static tables and embracing dynamic visualizations like slope graphs, Sankey diagrams, and bullet charts, the report can transform raw data into actionable business intelligence.19  
The integration of ratio values should not merely be an additive process; it should be the catalyst for a fundamental redesign of the UX.1 Implementing synchronized scrolling, diverging color palettes, and progressive disclosure ensures that the report remains accessible and easy to navigate regardless of the data density.8  
In the final implementation, the priority should be placed on high-level trends through the "Migration" overview (Idea 2), supported by the granular "Forensic" table (Idea 3\) for deep-dive analysis.4 This tiered approach respects the varying needs of different user personas while maintaining the structural consistency that is critical for truthful comparison.4 By adhering to these methodologies, the comparison report becomes a robust tool for measuring progress, identifying bottlenecks, and validating the success of successive evaluation runs.2

#### **Works cited**

1. report.html  
2. 5 Steps for Effective Ratio Analysis \- Association for Financial Professionals (AFP), accessed March 30, 2026, [https://www.financialprofessionals.org/training-resources/resources/articles/Details/5-steps-for-effective-ratio-analysis](https://www.financialprofessionals.org/training-resources/resources/articles/Details/5-steps-for-effective-ratio-analysis)  
3. Understanding Data Visualization from a UX Designer's Perspective \- Radiant Digital, accessed March 30, 2026, [https://www.radiant.digital/understanding-data-visualization-from-a-ux-designers-perspective](https://www.radiant.digital/understanding-data-visualization-from-a-ux-designers-perspective)  
4. The Ultimate Data Visualization Handbook for Designers | by UX Magazine \- Medium, accessed March 30, 2026, [https://uxmag.medium.com/the-ultimate-data-visualization-handbook-for-designers-efa7d6e0b6fe](https://uxmag.medium.com/the-ultimate-data-visualization-handbook-for-designers-efa7d6e0b6fe)  
5. Visualizing Ratios with Fluid Bar Charts | by Jasper McChesney \- Medium, accessed March 30, 2026, [https://jlmc.medium.com/visualizing-ratios-with-fluid-bar-charts-938872e7be64](https://jlmc.medium.com/visualizing-ratios-with-fluid-bar-charts-938872e7be64)  
6. From Data To Decisions: UX Strategies For Real-Time Dashboards \- Smashing Magazine, accessed March 30, 2026, [https://www.smashingmagazine.com/2025/09/ux-strategies-real-time-dashboards/](https://www.smashingmagazine.com/2025/09/ux-strategies-real-time-dashboards/)  
7. Dashboard Design UX Patterns Best Practices \- Pencil & Paper, accessed March 30, 2026, [https://www.pencilandpaper.io/articles/ux-pattern-analysis-data-dashboards](https://www.pencilandpaper.io/articles/ux-pattern-analysis-data-dashboards)  
8. How to design feature comparison tables that simplify decision-making \- LogRocket Blog, accessed March 30, 2026, [https://blog.logrocket.com/ux-design/ui-design-comparison-features/](https://blog.logrocket.com/ux-design/ui-design-comparison-features/)  
9. 4 Ways to Optimize the Comparison Feature for Scanning \- Baymard, accessed March 30, 2026, [https://baymard.com/blog/user-friendly-comparison-tools](https://baymard.com/blog/user-friendly-comparison-tools)  
10. Comparing Snapshots and Viewing Data Differences \- Skyvia, accessed March 30, 2026, [https://docs.skyvia.com/backup/working-with-backed-up-data/comparing-snapshots-and-viewing-data-differences.html](https://docs.skyvia.com/backup/working-with-backed-up-data/comparing-snapshots-and-viewing-data-differences.html)  
11. Ordinal Data | Definition, Examples, Data Collection & Analysis \- Scribbr, accessed March 30, 2026, [https://www.scribbr.com/statistics/ordinal-data/](https://www.scribbr.com/statistics/ordinal-data/)  
12. Nominal, Ordinal, Interval & Ratio: Explained Simply \- Grad Coach, accessed March 30, 2026, [https://gradcoach.com/nominal-ordinal-interval-ratio/](https://gradcoach.com/nominal-ordinal-interval-ratio/)  
13. Nominal, Ordinal, Interval, and Ratio Scales \- Statistics By Jim, accessed March 30, 2026, [https://statisticsbyjim.com/basics/nominal-ordinal-interval-ratio-scales/](https://statisticsbyjim.com/basics/nominal-ordinal-interval-ratio-scales/)  
14. Levels of Measurement | Nominal, Ordinal, Interval and Ratio \- Scribbr, accessed March 30, 2026, [https://www.scribbr.com/statistics/levels-of-measurement/](https://www.scribbr.com/statistics/levels-of-measurement/)  
15. How to Compare Dashboards: A Guide to Comparative Analysis Dashboards \- InetSoft, accessed March 30, 2026, [https://www.inetsoft.com/info/how\_to\_compare\_dashboards/](https://www.inetsoft.com/info/how_to_compare_dashboards/)  
16. Dot Charts Explained: How to Use Dot Plots Effectively \- Domo, accessed March 30, 2026, [https://www.domo.com/learn/charts/dot-chart](https://www.domo.com/learn/charts/dot-chart)  
17. Better Categorical Color Palettes, accessed March 30, 2026, [https://www.dontusethiscode.com/blog/2025-07-23\_categorical\_color\_palettes.html](https://www.dontusethiscode.com/blog/2025-07-23_categorical_color_palettes.html)  
18. Best Charts to Compare Two Sets of Data | Adobe Express, accessed March 30, 2026, [https://www.adobe.com/uk/express/learn/blog/best-charts-to-compare-data](https://www.adobe.com/uk/express/learn/blog/best-charts-to-compare-data)  
19. Good Data Visualization Practice: Slopegraphs | Forum One, accessed March 30, 2026, [https://www.forumone.com/insights/blog/good-data-visualization-practice-slopegraphs/](https://www.forumone.com/insights/blog/good-data-visualization-practice-slopegraphs/)  
20. Data Visualization Best Practices: Make Your Data Shine | Integrate.io, accessed March 30, 2026, [https://www.integrate.io/blog/data-visualization-best-practices-make-your-data-shine/](https://www.integrate.io/blog/data-visualization-best-practices-make-your-data-shine/)  
21. Compare user interface \- IBM, accessed March 30, 2026, [https://www.ibm.com/docs/en/dmrt/12.1.0?topic=models-compare-user-interface](https://www.ibm.com/docs/en/dmrt/12.1.0?topic=models-compare-user-interface)  
22. ‎Use Side By Side Compare Mode in Reporting Dashboards | Sprinklr Help Center, accessed March 30, 2026, [https://www.sprinklr.com/help/articles/advanced-features/use-side-by-side-compare-mode-in-reporting-dashboards/649c24a1efca565f6513bbf6](https://www.sprinklr.com/help/articles/advanced-features/use-side-by-side-compare-mode-in-reporting-dashboards/649c24a1efca565f6513bbf6)  
23. Compare two snapshots | Memory Profiler | 1.1.11 \- Unity \- Manual, accessed March 30, 2026, [https://docs.unity3d.com/Packages/com.unity.memoryprofiler@1.1/manual/snapshots-comparison.html](https://docs.unity3d.com/Packages/com.unity.memoryprofiler@1.1/manual/snapshots-comparison.html)  
24. Use CSS Grid to Make a Fixed Sidebar with Scrollable Main Body | Paige Niedringhaus, accessed March 30, 2026, [https://www.paigeniedringhaus.com/blog/use-css-grid-to-make-a-fixed-sidebar-with-scrollable-main-body/](https://www.paigeniedringhaus.com/blog/use-css-grid-to-make-a-fixed-sidebar-with-scrollable-main-body/)  
25. Achieving synchronized scroll for dual-column layout with CSS \- Stack Overflow, accessed March 30, 2026, [https://stackoverflow.com/questions/78637763/achieving-synchronized-scroll-for-dual-column-layout-with-css](https://stackoverflow.com/questions/78637763/achieving-synchronized-scroll-for-dual-column-layout-with-css)  
26. Practical CSS Scroll Snapping, accessed March 30, 2026, [https://css-tricks.com/practical-css-scroll-snapping/](https://css-tricks.com/practical-css-scroll-snapping/)  
27. Best way to visualize data comparison between two forms? : r/UIUX \- Reddit, accessed March 30, 2026, [https://www.reddit.com/r/UIUX/comments/1n4sku5/best\_way\_to\_visualize\_data\_comparison\_between\_two/](https://www.reddit.com/r/UIUX/comments/1n4sku5/best_way_to_visualize_data_comparison_between_two/)  
28. All You Need To Know About Bullet, Spark, and Waterfall Charts \- Fusioncharts.com, accessed March 30, 2026, [https://www.fusioncharts.com/blog/what-why-how-bullet-spark-waterfall-charts/](https://www.fusioncharts.com/blog/what-why-how-bullet-spark-waterfall-charts/)  
29. Sankey Charts: Visualising Movement Across Stages \- Perceptive Analytics, accessed March 30, 2026, [https://www.perceptive-analytics.com/sankey-charts-visualising-movement-across-stages/](https://www.perceptive-analytics.com/sankey-charts-visualising-movement-across-stages/)  
30. Visualising and modelling changes in categorical variables in longitudinal studies \- PMC, accessed March 30, 2026, [https://pmc.ncbi.nlm.nih.gov/articles/PMC3938907/](https://pmc.ncbi.nlm.nih.gov/articles/PMC3938907/)  
31. A friendly guide to choosing a chart type | Datawrapper Blog, accessed March 30, 2026, [https://www.datawrapper.de/blog/chart-types-guide](https://www.datawrapper.de/blog/chart-types-guide)  
32. Bump Charts Explained: How to Visualize Rank Changes Over Time \- Domo, accessed March 30, 2026, [https://www.domo.com/learn/charts/bump-charts](https://www.domo.com/learn/charts/bump-charts)  
33. Best Types of Charts and Graphs for Data Visualization \- ChartExpo, accessed March 30, 2026, [https://chartexpo.com/blog/types-of-charts-and-graphs](https://chartexpo.com/blog/types-of-charts-and-graphs)  
34. Discover different types of charts and graphs | Infogram.com, accessed March 30, 2026, [https://infogram.com/blog/different-types-of-charts/](https://infogram.com/blog/different-types-of-charts/)  
35. Sankey Diagram Explained: Examples, Uses, and How It Works \- Domo, accessed March 30, 2026, [https://www.domo.com/learn/charts/sankey-diagrams](https://www.domo.com/learn/charts/sankey-diagrams)  
36. Sankey diagram \- From data to Viz, accessed March 30, 2026, [https://www.data-to-viz.com/graph/sankey.html](https://www.data-to-viz.com/graph/sankey.html)  
37. what is a sankey diagram? \- storytelling with data, accessed March 30, 2026, [https://www.storytellingwithdata.com/blog/what-is-a-sankey-diagram](https://www.storytellingwithdata.com/blog/what-is-a-sankey-diagram)  
38. The Sankey Diagram \- PolicyViz, accessed March 30, 2026, [https://policyviz.com/2021/02/02/the-sankey-diagram/](https://policyviz.com/2021/02/02/the-sankey-diagram/)  
39. Which Type of Chart or Graph is Right for You? \- Tableau, accessed March 30, 2026, [https://www.tableau.com/learn/whitepapers/which-type-chart-or-graph-right-for-you-ungated](https://www.tableau.com/learn/whitepapers/which-type-chart-or-graph-right-for-you-ungated)  
40. 12 Table UI design best practices for better data interaction \- DronaHQ, accessed March 30, 2026, [https://www.dronahq.com/table-ui-design/](https://www.dronahq.com/table-ui-design/)  
41. Top 5 UX/UI best practices for creating insightful reports \- KPMG International, accessed March 30, 2026, [https://kpmg.com/pl/en/insights/technology/top-5-uxui-best-practices-for-creating-insightful-reports.html](https://kpmg.com/pl/en/insights/technology/top-5-uxui-best-practices-for-creating-insightful-reports.html)  
42. When Waterfall Charts Are The Best Option For Data Visualization Reporting | Sigma, accessed March 30, 2026, [https://www.sigmacomputing.com/blog/waterfall-charts-data-visualization](https://www.sigmacomputing.com/blog/waterfall-charts-data-visualization)  
43. Your guide to Data Visualization for Comparison | by Shashank Sahay | UX Collective, accessed March 30, 2026, [https://uxdesign.cc/a-guide-to-data-visualization-comparison-part-2-80b99b91e461](https://uxdesign.cc/a-guide-to-data-visualization-comparison-part-2-80b99b91e461)  
44. Data Viz Color Selection Guide | Atlassian, accessed March 30, 2026, [https://www.atlassian.com/data/charts/how-to-choose-colors-data-visualization](https://www.atlassian.com/data/charts/how-to-choose-colors-data-visualization)  
45. Which color scale to use when visualizing data | Datawrapper Blog, accessed March 30, 2026, [https://www.datawrapper.de/blog/which-color-scale-to-use-in-data-vis](https://www.datawrapper.de/blog/which-color-scale-to-use-in-data-vis)  
46. Start with Choosing the Proper Palette | Towards Data Science, accessed March 30, 2026, [https://towardsdatascience.com/use-color-meaningfully-choose-the-proper-pallet-2cfbb71a30f4/](https://towardsdatascience.com/use-color-meaningfully-choose-the-proper-pallet-2cfbb71a30f4/)  
47. Data Visualizations \- Technology Accessibility \- The University of Alabama, accessed March 30, 2026, [https://accessibility.ua.edu/accessibilityresources/accessible-data-visualizations/](https://accessibility.ua.edu/accessibilityresources/accessible-data-visualizations/)  
48. Data Visualizations – Accessible Technology \- University of Washington, accessed March 30, 2026, [https://www.washington.edu/accesstech/dataviz/](https://www.washington.edu/accesstech/dataviz/)  
49. Data Visualization \- Center for Digital Accessibility \- The University of Chicago, accessed March 30, 2026, [https://digitalaccessibility.uchicago.edu/resources/content-creators\_\_trashed/data-visualization/](https://digitalaccessibility.uchicago.edu/resources/content-creators__trashed/data-visualization/)  
50. Data Table Design UX Patterns & Best Practices \- Pencil & Paper, accessed March 30, 2026, [https://www.pencilandpaper.io/articles/ux-pattern-analysis-enterprise-data-tables](https://www.pencilandpaper.io/articles/ux-pattern-analysis-enterprise-data-tables)  
51. Designing effective data table UI – best practices and tips \- Justinmind, accessed March 30, 2026, [https://www.justinmind.com/ui-design/data-table](https://www.justinmind.com/ui-design/data-table)  
52. Making data visualizations accessible \- Vispero, accessed March 30, 2026, [https://vispero.com/resources/making-data-visualizations-accessible/](https://vispero.com/resources/making-data-visualizations-accessible/)  
53. Creating horizontal scrolling containers the right way \[CSS Grid\] \- UX Collective, accessed March 30, 2026, [https://uxdesign.cc/creating-horizontal-scrolling-containers-the-right-way-css-grid-c256f64fc585](https://uxdesign.cc/creating-horizontal-scrolling-containers-the-right-way-css-grid-c256f64fc585)  
54. Horizontally Scrolling Panes with clean HTML, modern CSS and no JS | by Ada Rose Cannon | Samsung Internet Developers | Medium, accessed March 30, 2026, [https://medium.com/samsung-internet-dev/horizontally-scrolling-panes-with-clean-html-and-modern-css-7372596932c7](https://medium.com/samsung-internet-dev/horizontally-scrolling-panes-with-clean-html-and-modern-css-7372596932c7)  
55. Card UI Design Examples and Best Practices for Product Owners \- Eleken, accessed March 30, 2026, [https://www.eleken.co/blog-posts/card-ui-examples-and-best-practices-for-product-owners](https://www.eleken.co/blog-posts/card-ui-examples-and-best-practices-for-product-owners)  
56. Comparison Tables for Products, Services, and Features \- NN/G, accessed March 30, 2026, [https://www.nngroup.com/articles/comparison-tables/](https://www.nngroup.com/articles/comparison-tables/)  
57. Comparison Table \- UX Patterns, accessed March 30, 2026, [https://uxpatterns.dev/patterns/data-display/comparison-table](https://uxpatterns.dev/patterns/data-display/comparison-table)  
58. unified/side-by-side diff controls are confusing · Issue \#324 · Reviewable/Reviewable, accessed March 30, 2026, [https://github.com/Reviewable/Reviewable/issues/324](https://github.com/Reviewable/Reviewable/issues/324)

[image1]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACIAAAAXCAYAAABu8J3cAAABmElEQVR4Xu2VTysFURjGD0oWRLKQlYVkg5JkIaV8ABILJQvZyUI2/pQiGxsfQLEhX4HYKkkJCzvfgGQhG/E+5j3TM8/MFdbzq6fb+zvvmXPuvXNmQigp+T31lnPLp+XSUpUd/pFVy4vlzTInY2DJcmzp8rrTcmhZTDuctpBsoM7rFq+r047K3FvOpL6gGmyF5Hqc20yH8xqSHTPXlndxSkNILqrANVK9Ydm17FvWLTU0lgETp8RhQtEizF0o7oHDohFca4TqQoZDMnFI/Kz7JvFM/JkV9WvhFxvBDYNJfeIn3Q+IZ3TBiPoVy7a7A//co/FvNn2gR/y4+2nxjC4YUY9Tc0o1wDg2l4LjBtnL0phwPyqe0QUjlTyT64n3yCBLY8Z9q3gmdzFHfdEp+Qgyt9bFf04Njn1RD9yD1E9UR5ebC4Fzzpy4Z7A5BpvXHgDXL/Uy1dHl5hZ9e9RjVD+7WyAH4Oap3nHH4NHfTHW8HTrIpRyF5H/DJ5r0PdBteRQH8FpA/5XlJiRP46L3VPwiMe2Z0ZKSkj/yBU1+eza4cXUEAAAAAElFTkSuQmCC>

[image2]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAA8AAAAXCAYAAADUUxW8AAAAf0lEQVR4XmNgGAX0B6boAqQAdiB+CMSHgJgRTY4kcBGI7wIxB7oEKWAnEH8AYil0CVLAAiD+DcS6aOIkgVYg/g/EdugSxIBsBojmMHQJfKCRAaLJHl0CH5jFAPGrOroEPrAViN8BsRC6BC4AShhngPgWAxnxC0qeFKWsUUAEAAB9bRG5uuY4DQAAAABJRU5ErkJggg==>

[image3]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAA8AAAAXCAYAAADUUxW8AAAAgUlEQVR4XmNgGAWDG3ijCxADZgLxbyBWQ5fAB/YB8ScgFkGXwAVYgfgqED8CYg40OZyAF4hfAfEZIGZCk8MJJID4KxCvR5cgBoACARQYU9ElSAEwF2xClyAFcALxMwaI3xnR5IgGLEB8HojvMpAQ6tgAyCvvGUiIb2wgDV1gFBAJAFQzEhODoxRHAAAAAElFTkSuQmCC>

[image4]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACIAAAAXCAYAAABu8J3cAAABr0lEQVR4Xu2VTStFURSGl498lIGBgWSsDHwOJImJgYx8xIAwMFLyA6SUiaGZX0D+goEMlDJQSkok3VJmKCkGxHrvWvu29rJPLuPz1Nu5693v3u17ztrnEOXklE8D65D1xTplVcTDmTyyFliNqknWU5QQMHZPsv6d1j9oIQnUad2kdWUpkQ1yXq1RgqiWZBOBKpJcj/GKvLD2nXfGendeCiy4xdphjbixAO6ap5316U0sNuO8dfV/o9zMsvO61C8xpMagNZlF9ZPP0lDORtAzyB0ZD3dp2NS0ShLqtSYzrX6f8z3I3LIuWSesD1Z1lJAauaBn1liUYDZJBjudP6H+rPM9yKAZAwfqedDAdjPYeMSSDuCZWabUz2rALNpI5q0ZD2u86e/QCtB5KWEG+q3JzKvf7HwPjqIH865c7SmQ82vU+M+pQW8gE94/oF69Y61Dr6WAP+CNbWtQ+lljc5YC69V5oyTz5rTu1jrFDz/171GPmzocwRXjoQFvTA3QC6EfApi34TzUF84rskfypsMVE3GsLR0k3wgPvjPIP+gVRzgF3t4Yv9brbjyck5PzN74B1gR4fEUhSxgAAAAASUVORK5CYII=>

[image5]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACIAAAAXCAYAAABu8J3cAAABhUlEQVR4Xu2VvSuGURjGbx/5KINkkMw2lEEGmQxGHzEQBot8ZpXJYlE2/4Es/gCDSSmDUSlJipTEIIUi7qtzP5xzdc7r6c34/Orq7fyu+3k6b+/znFekoCA/DZpDzZfmRFMR1kkeNdOaRsuI5imYCFnVzLHMaBW3gTpbN9u68mciDeY4bcGEyK7m3TpkPqx/edbskTvVvJGLgRtvanY0A9TFKLkRlOPk1s3/RZ4Zn+RG+sWVfeRnzON3L8W/bWRZXNlNfsx8D3kGM5eaM82x5kNTHUyEJDeyIa7sJD9sfoI8g5lab31gLgW6BZZgVlzZRX7UfJ4H0Kdd3HVrXBjolliC7BnpJT9lvoU8U8VC3HXnLI3kRmrEleW8NXg2MJOdP6De3JHnfNCtsMxAuU0u9ltjcz7Xmhdyg+KumySfgQ6na5TYt8d6yFvj2IZb9BxO0AtvDV4tMZrE3WOLCx8cw5/2iWG81j4dmityAP8zmL+zT7zCzL7mQXOrubHcizv2CwoKyuIbP2xpIE4L7H0AAAAASUVORK5CYII=>

[image6]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADUAAAAUCAYAAAAtFnXjAAACRklEQVR4Xu2WP2hUQRCHR/yDEAtRtNGQFEKwE7QQC20txSKQIpVgEwjEIpAgWCkqiIKClRIrQbARrCLBwiDa2KSysEiImEoQAwkJ6vxuZu7mftm9kOIwxX0w3O038967fe/t3Ir06LFrWdM4yHIXc0RjiGXmpsZfje+cIH6K1UVgvJHGz1ulXeO8tK73gXJt5B96gHLMMamfEP4Pyy5R+w0NxjVua0yLFX5rT28hJvWOE8p9sdwTTnSBjpNCMn9H7E2OiUnNckKZEsv95kQXqE7qmtjdDeJOLyTHdJoUHHLDnFAuabzSWJLy2ruiManxzMdYBjc0Hvp3BteZZwnyUwriadWoTeqp+1vkwahY7rSPR3x8olkhMiHWqOCvaoy5v+Nun48DuI/kGnez9O4/FjvgEyecmNQvjc8aX6TVAQ+luswZsXxfchhvpjE45f4leTg8RXZbfiNkDeRq+dqTwgXgD5MvsV9aNyIz6G6APNzdgsNNbXJZyu91MCN20Bx5UJsUgF9l6eD1Qv6rxnWx1s+TOunuOHm4ewW3zmI7UFOq69TSa8fgjsLnBY9Xj2uxxuCwW8jA5YYW7m0MLoh1oe14LXYg18ak3pMHtUnBLRZc1L7wzwF3R30c1CbVXHtxsp1EBvstODQIJurPpnF85p0GGkKsKTw9dDhwzh3v6eBmCq7xtvT7YKfxCAeL7fWWxf5rECvSfjF0t1grbzQeuN8jVh/nwy4GoINGW8ZaREtHHa6BDTa68w93CNRfFLtuuB49/hf/AKxG14MGzCh7AAAAAElFTkSuQmCC>

[image7]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABwAAAAUCAYAAACeXl35AAABdUlEQVR4XuWVvUrFQBCFRxEURBBrH0IQGxsR1E7BWhAfwErsLzYKWvhT+QMiglhY+Aq+gYjaiEgqBSsbURF/zrjZZPYk2QTb+8HhZs5sdjKbzV6RdmMG6mCTGGPjP/RBP9AQ9AzNhemMc2iHzQqWoGs2Pe/Qgom1uGoVmoRW0vjbjKnDz9HDCUUTvRR7BtPfOwnHxFiGHsTNk4Qphy2gfFE8Cm2TF8PP57vsMrksMUCxhR8gxiK0ll63xM11n6cdCbSXXmvh4zz1tzRNl1Lhh/VdFna/bogzCbuZgDZNXMc8tEXehriCV+SXYov3Q0/QpfEY7s7ju4ySSLil7Q2f5tqjh8YumykH4u6/ID9jClo38RH0YuJDKb6Tug6iXXIHb9CtiaehEROPQycmLuNUKgo+Qt3k6XF3Y+JZCQuWTlRCYZy+hxab4o64VxPvS76kw5IvVxMF6JlahQ72RT6Mr58TTxpThu6kTmsQ+o+iG6fR99S+/AL81mmq0HBL3gAAAABJRU5ErkJggg==>

[image8]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAB4AAAAUCAYAAACaq43EAAABm0lEQVR4Xu2UvytHYRTGD0qUQTLIYhBZUAZJUmRVfsSgRMkmgyx+lJDZf8BCViMxmQyyMMpuoAgpifPcc973nnu63+9gsPh+6une5znnve+9733vJSrxn6hhnbO+WZessmy5KJsk475Y664GllhHrDb1raHQSDKwSn29+vLQUIQz1qDxK6xn48E2yfWsEl5I7shyxfpwWR4PPiC5cIPxG6xd1h7JilSEAhong1HQEO+sAMOU34OsyXhca8D4hH6Sxj6Xz2he63IL9kVYuhbN8B79zaxRzsSLJI1dLp/QvNvlnmNKJ79mvWbLCXjvOyQ9+3qkLT3pSPsSRjWfcnkeN5RODrVny8muPnUZzZE0d7p8XPMhl3vwhFgdcEfp5NWxowDhHfe4fFpzuzs9B6wLl/WSjLs1WdzFlkqSxt/satSbfcisUnYszh+Nj6CA78xyornF/5VQH3MZmGfdG4++ZeMjeU8HP2L8k2YLJsMq+XEAGVYy8M6qMx6vN3JI8q/FEQPxmVmwU+1TBGZJ+t9Yn3puJwmEGw8q8Tf8AJRwat4mXbkeAAAAAElFTkSuQmCC>

[image9]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADMAAAAXCAYAAACmnHcKAAABbklEQVR4Xu2Wu0oEQRBFS1R0MwMRFMFA2My/MDA2MBH8AhNTMfcPTIT9ADONFMRAEYyMBFFEBPER+AARRRD0Ft3N1pQz0zXQCkIfuOz07aqdvrs9D6JMJpOCCehLmxU8QgvQkNcs9FSoSEs/9KHNOjiINUyolRovVKThjIrnMLELvZK9getWoTVoWs39Bi9kXNsotAU9kLGB7HWpMIcJRX8VZkwbBkxhNqi715uGuYBOoEPoE+orVFTTaP97omGGyV0rgaZhBsR423sWnqE9bUaIhtGTTcJo2uR6l/VEImrDrJNbgKRJmF5tkOs91WYiasPsQAdKYS/zcadb+gO+VrhuUHgt7+0LLyW1YcoIYTQranxF7pkkmSHXO6/8MuagEW1GSBKGX1HYWxQe3/3OxZh594rRQ+XnifFGxp5j6B669rqDjvzcFHTpjyX8XsZffus/+fZsZRNa0mYF/I/wesLabsj9wJOyKJPJZP4/3+OgdJkU4NmOAAAAAElFTkSuQmCC>

[image10]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAADIAAAAXCAYAAABJXhw0AAACg0lEQVR4Xu2Wy6uOURTGF3IrIkmS+Atccs81MpBTch+QKBkyYyATBgYMGEghBkpKKUNFOpNTEhHKRJJLTFxSZOKyHutZ77f2et+v8w3OSef0/erp2+tZ+/3evfe7byJdunTplLGqXtUf1d0yVTFBLIc691UjynTFUdVX1Q/V/pQbVBaKNW4y48WMIzPojWM8lfHIqobxTHUnxX0hHlTQoMcN3pMQf1NdDzF4qPoZ4olSHwAAb1I2B5opYi+6mPxH9B2Ud4YYHKPvPE2xA+9KNgeaPWIvOpv8e/TBapZXttL/2EvfpyTK7TriPgYDA3CV8TzVKam/f6ZqlWqZaqlqLf3lqvkUyhWzxV5yIZrKG/pYC4dYXlDUENlBfwnjTjpyRPWd8W/VJvqX6Hnj5qiO04NO0scGgvit6iC9CiSwKLMHYeGfYHluUUNkC/1djDvpCNjOeFTwANZhfh67KTz/Yh/FlkMj68Uqj2F8WGyhw8OuhC0UZUyDyDb6eB7kBjvZx1doqofpA/9A8nfTP6/aV6bqTBM7I56LfdZX0nqZrxHM14ivr+mMc4Od7Pek2Bkt5t/MCbF2NT3TL/Hl+FIo97drNU0NAO9FiNt1ZI2YfzonpNWe18kvyCPmHtZAjM+EGNym76Cj+X8AvEUhbtcRvzX4oetggOD5oVxb5A6S2A0cHHSfQwzy6APEmxu8OMextebnvCMvg+eNvBG88WK706fg3RKrNyt4FVjESOIh/PYW2RbXVL/4i3rYljMYOeQeiN0WcPLnO5l3BHc35FGGNoQ651QfVO+k7MgX1Xsq+v+FdlNryLFVhkFHsH78TnZZ6jvhkGGj2DUEZ9IK1boy3WV48BcZhcS6NqWzlQAAAABJRU5ErkJggg==>

[image11]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABoAAAAXCAYAAAAV1F8QAAABiElEQVR4Xu2UTytFURTFNwMUSjKQfAakSBITzIjEgESZ+wRKDAxMxAwlKRkYmBr4AAZKiomB3ogykhKSP3u9s++17zrvxZu/X63uWeucu8+575x3RMqIjKoqOCQGOCiFetW3qkP1qJrJdqecqLY49NSpziQUO5d41W+qeecxDlpTDalWzH+5MREtEgbVmG8yX5mOCL6WfEKrPW8lOybiWXVE2YWEr0jwhcEn+V7VJmURKDJF2ZLlCWg3kvfwxBH9El7qo3zO8gbzOdW2tTHhgbXBnfzxk4FFCQU7KZ+0vNtl2Ohjya5+ULXhfFFWJRRso3zc8mnKGT8pvv5BdemylAUJBdspn7AcKy5GTn5PKvD79uHaeZI96qF81vJmyhOGVevO76uenN8T+i9Wyf9OHcMrflXdOD+i6nI+Dwryhp5aXoh7VTVluJauncceRxMVWj38GGUAl+oyhxKuohfndyS+xvIcSjhBeGISHPtC+NuCwXtJ8XffUSq7kr3/GNzwOBBX3FGmTMoPhgtYv+5Dt0YAAAAASUVORK5CYII=>

[image12]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAGsAAAAXCAYAAAAMX7G2AAADv0lEQVR4Xu2YS6hOURTHl7dCJEkoBgoDj7xDTCSRIo9CHiUmpCgDMlIoA0xJYiDFhCKKdCfyzrOUYuCdkAw88ty/9t73rm/Z+9zvu9/tcuv8anW/9V/7rLPP3vuuvc8RKSkpKSkpaT88d/bV2e9g/P6g/I/OBje2bn24xxYr/of0dHZJfH+vOetQGS6km7MG8deSI8d28eP92dlaE6sgTo6FBOjbbKAGLlghsFB87i82UAc3nT111t0G6mCg+H7GnP2C37GxRZ7x4tv2Cf7E4FseOLto/CvKryA3WVAUq4aia4daoZU4K36VMtD18snZCaPdEl+FmoNnv5PQ7iq/V9AsaL2tCEUTEmOdbKBKcnnbgsPOvjsbYwM1QP+XGm1H0IvoK77NIaPfDnrkvvEjaEesCNVMlmWms5Pi971U0v7iB4pr5wabreJrnO12dkppkaniVx81fpaJtYRd4vsxxwaaYYb466YbfXXQY3lLsVJ8mwNGvxz0SG58c3oyQAn55uyX/F2fY0dGBn9Z8Ac1tvAHByYRnd/YRhXfF2Lk17wWX8Yi1PJXyq8H7s89V9lAhk3i248z+pKgTzK6Zoj4NgeN/izo7H2QGnvI6Y2BG8HY4PDP60aKseLjPZSG/0P5EB8qBzE9WewNqfZoe6zYQshj+55jp/i2o40eD0fLjW6hDWNpNYzDhvYtOT0bQHtnxQRdpKnkaWqdLPx7yo+kctfKUfF5Rhi9CI7Q3NfueYuC3lyJJk67rsHfKr68o8VqVTT2KT0beCteTx2FN4uPPXa2Xvyg2xwtmazUkZWTXVGeIs45ey9NZacW4p41xehxGxhg9BTs3ey9D52NEv9qoZ8lN/Y5PRvgvQWdPUlDqUSPKwYogTbHYqNdV78hNVnUdEuufzk6iz8yP5H0QqsWno/7tuQ0mMM+C68GqVxoj6wINkGkQbx+2uipQdU5joW/C5QGfB3RENOTVdRxYs1BOeZ0yqKo5StDEdx7v9F40bf9ZEL5L9KkxhWfPS/CdbYNoE2wIsSkrEjNfBWD4c42BF8P8jBp2ldYjRzJgcFDmxZ8+7XC5mHTR9P/ySuCVg28SrQ2qf8ifBZihIWhxymCz+ejCC/TdsEC7dYpf2/QKuAt/I2zF+JX5Evx+4OGAeBCvonF0x6do33sIEdcYPVfDb8j8WExvrEBk8g+wv0wfms4rsdrcp+r2pLjzn6Gv/p5NWfE7+MaDia0j2PVUBFtglJNnO2F8s28tFZlKCmpn3k1WMk/ZnINVlJSUlLSfvgDb1hHghZ1y0UAAAAASUVORK5CYII=>

[image13]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAKcAAAAXCAYAAABu3F+ZAAAFWUlEQVR4Xu2ZW8imUxTHl/PIYaZJk0TzhZgU0zgnKeWKiOSciIYLGiUuHEqIC4QbySFuSHHhkHJM3wXFIOe4QM4kp8j5uH/tvb53fevZ+5n9vN87r5lm/2r1ffu/97uf59nP2nuvtR+RRqPRaDQajUZjemwf7Nlg/wZ7Mdhm86uL0P66YOcEOyPYqcFOSbZranNxsAeCrUjlvYLdF2xNKk+TT4P9JvG+Mf7/zpR/kNF9rw+4BuOxMXC5xPH4Jdi5rq6PbYLNSnxWfKpEVf+7SOxoUSrvlMqbz7XIs5uMXmrOqIdrM3VvpLpJwADwkFv4ih70PjwMGPplvmIg73ohcILEvn/1FRsgbwV7xpVfMOUSB0h8xiWpfFAqe6r7/1HiymZ5ReKq0scFwW4MtkriarhHsN2DXRrsLtPuqmC3BLsn2JUyzIlKbBXs7WCfyGhSDaHknNBXVwMvJuecMOOFKXKMFwrsIPnnR1vsRQdtXstor5vyoP4RT3YaTpTrwPKUFyQ6Dcu0hb6OdNq48OK/lmGhR44+B9S6cScRE7vknP8HdwT7U+ICUsObkh8bNBaYEksltrnT6a8mXanu/4gkHm7FwFlJ1+W5lr+8ELhCFu6cyyVuhw/7ijGpcc4cV0tcGV6S/DMRDvBbYtujkylnB7s+2ENGU5gI7EJfSGwzCZ6TuCsSpg2h9PwlXTlTYv2tTuc+7O9K/XR0khKE/a0YOCnpBzu9j9slbuEeXhhJE/3dm/7abb8PYpZ/gt3mKxZIZyAkxt6/S7xeLt6m/R+ujBMqe0pMdtBZ3fnfJj83pzr6txya9G1TmQWB8sq5FvWwc70j44c7kBsbKOnKcon1rNQW7gVdJ0mpn45+TRL2s6KMgvfTnd5H7oLAC/IhAG1x2HXxU7DHvTgBdCDWJiMgp/yEbeRga/zKlPeR+JvtjAZopW2dOu+caCwGlvOTXgtxHBOCkCI3sYbQcZJESbdQz1h6DWOhsWVPRyeFR/Cz9MSkH+X0EjdJ/oIlOjfSw44SV6iXZeEDr5Suj/aNFwtw5JQbO7Ra52QLz90H2zy6zwU8Owf7WSYX7kDf2OR0C/5Cm61TmeSYZAhN312pn46uMSdbi0XjBx6+Btoya3PkEou/JX+DfWwpMZj+WMbfspTOQCRYfdBL/X8psZ64Sl8EpxUWtPecplBnnfPDpOVAf9qLDpIcVvRJhj2lsSnpnmUSj/c4TdlXus9Y6qej4+EIfobWZOsW2t7gxQR132a0If17CBPoc2iwr5Suz+qMfprTieXQn3c6mo/X0d43ZcZSoc4656NJ8+h78ZlvCV1BH/MVY0ASlbsntNKO0Icf60H9I3IOaXky6RY7yJbjJLa9yFckqLsko/n+x4HgmyRmxunronT9WYn6I06/O+kWzuTQOHj+yOhorO4KiZBCnXVO/QByoNGALB+9tIKXIKki42cXG/eojYXKPyvk7tP7RG5cKZPDKEP6z66SlI83Zf3Ed6HRFLJ06viEmYNzT87AFA0lyG4nBc9AUlCLDiKhguVYUwd7S/zYoBPwsKQDR1s68PaDBV+r9PerJWaxCrpPiDhq8RrtckdOtfBcHHl9IMMdHLg+966wK3ofyfkEZXvOzSShnaem/znulxgH8pdG/ru3xg45NLNnBSlhv19jM/NqpwdORMb9mcQk63OJzmR5UOI9ctBvz2312A0jpGCr14ltzzxZsXhB6HpKQVt+w/UwH+ao82O8h9pEtAa2+u9lWAiEQ3MvnGTg5IybX4lzPkFyyO8YW/7OzqsdUdN/YxPiPC80Fgbfg2ut0ZgqhwywRqPRaDQajcaGx3/al8epVoxgQwAAAABJRU5ErkJggg==>

[image14]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAKcAAAAXCAYAAABu3F+ZAAAFAklEQVR4Xu2ZWch2UxTHl5mMFy4k9X5JhJBZEikXIjJkzkcJF+TCHbnhgqJwQ5HcSaEMKWOSkKmUIRL6zJIp8/AZ1u/Ze73Wu+x9nv085+n1lf2r1fPs/95nn3PWWWfvtfcR6XQ6nU6n0+l0Vo9t1J5U+0vtBbWNVlZX+UptrdoO2U5R+3pFi8S8/S+aj9R+kXQdGP+5Xit/q7bLcuvFwzkuj+IGypWS/PGT2gWhrsaras+rXaJ2rtpZameqnZHNaI0b2VmS07bM5R1zeePlFnXsoXqLD3dM/y0Q9Dhxk1gxgF1rhAeCfkWsmJG3oqCcLKnvn2PFBsjrak+E8nOuXCPGgjcffLEOi3Ez4Tu1u4P2iqRRZRp0ep3arWrHhDpjTP81NlN7Q+1D+SfoZ8EcUmKorgVGglJwwpoorCLHR6HCtlK+f7TtoxigzVFqe6vtprZrtthfS9xMoOHpQbsq69NobTNv/xEe/BcyPjUYCkCrm2Uk9vDi1YLzv+A2td/Vdo8VFV6Tsm/Q7oxi4OUoKC+q7Rm0Uv//4khJDY8I+nlZJxiGmHaSsf0bS5Kmw/tjxZy0BGeJqyXlVTj86FAHpAMcS257XDbjfLVr1e51msGLcIPap5LaLIKnJM1apFGzULv/mj7E4Wr3RVEa+7lMUsMDgn5a1g8JeoQ270qaYslJ1qtt6urH9n+w2p9qt8SKkZQcTW78q6TzlfJh2v8WygShwTTGYged0Z3/fvFzY66jf89hWd8ql3lhKe+33KId0p03Zf50B0q+gZo+RK39tLiZcI2khvsG3ZL3s4Meoc0Wrvxo1oyx/X+v9nAUF4A5+qVsJPyUH/GNAkyNn7vyXpKO2dppgFab1qmLwYnGy+q5OOutkCfyQpBSlF6sWTDfRGp6DVKAWhowLW4msEWAGN/SU7M+mKwWIK/hOFa9sIj+t5M0QpHPjHW8UXM02pdRrMDqsnRvaK3ByRReug6mefSYq0d2UvtRFpfuwJBvSnoN2i5FsUKMmwmWEzK1eNijQufmhygtGvzDGdu/h2GfZP0DmX/KMmqOZvRBr/X/maT6myW9WPzff0WLpL0dNIM6H5zvZ60E+uNRDPBQGdEXmfbUfFPTS1wow22nxc2EzbMY39CW1TQ5Q3yQ5E1oz+TymP6HeEzSRu6syb5RczSjMzqbxx5yOfRng44W82k0fGNwrwZ1PjgfzFrE/HZ7rKhgI+hDsWIOWESVrgmtNiNELDZKtMTNMog3Ba2UA3gnwzq1H4J2rKTjznFaa//zwDYJi5g1QZ8G5y6d/2lJ+gNBvyPrHvb80A6U5AsDjdHdYCFkUOeD0z5QHOQ0YJUfH2ALPGRW/OSe8261MZDEe4XSdcaYMGr+hXXSFjcTSqMY5ZNc2T7xXeo0cq53XBnY7olfQFr6HwvnYFHQijkvrhBPcHWwh6RPcSdmja0Rg/tEY3HnPyjwtcqOZ3pbcnXocUHElk/UaFfacmqF+2LL6z2ZPcCB83PtxvVZ85RiwvA+jLTGzTJ3qf2Rf+mULSDPPpLyo8haSe15W/mtfeKa1v9qQRCx4v5Y0iLrE0nB5LlH0jWy0b/e6bYthpFSMNXbi+f3PBmx+B6NTvoBtOUYzofx32PBj+GnloViK0z138hsKRABzbWwk0GQ47c4EtdiAjjW+y7SGjed/wkXRaEzDr4Ht1qns6ocOoN1Op1Op9PpdDY8/ga3wL4uRq/PqAAAAABJRU5ErkJggg==>

[image15]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAKcAAAAXCAYAAABu3F+ZAAAFHElEQVR4Xu2ZW+htQxzHfxx0Tq6dTjpJ+T/IrRAHR5JSntxyiaKEhAcnD9Ip5yg5Jx4oPPDgEilSPLikXJMHyq3kFg/I/ZZb5H6dj5nf/v/+vzWz9qy9d9uR+dSvvec7s2bNmvmtmd/MEmk0Go1Go9FoNObHDsGeDPZXsOeCbbU0u5fHJV73dbBzXR5cEuyeYPuk9F7B7gp28ajE/Pgw2M8S24vxn3Zr+ttgu49Kzx7uQX/8F9ggsT9+DHaeyysxZKyr6t9NYqctT+lVKb31qEQZym2b/p+e0p8tZv/D5qRbe2VJiengpeIhl/mMHrQdHjoM/TKfMZA3vRA4WWLdP/mMLZDXgj3h0s+adInasa6u/zuJ3m55SeKs0sdjwR502sMSG3S80a4Idn2w24NdLsOcqAQvxOvBPpDFl2oIJeeEvrwadpG8c8KCF+bIcV4osKPknx9tZy86asZ6UP2IzHoWKs5VYPlNYplTjLZf0j43GnUdbdLTwMB/IcNDD0+fA2permNr4MUuOee/wc0Sx4oltoZXJd83aDhdHzVjXV3/UUk80oqBs5OOM5RYHexOp2l9Lxpto4xv8Dj2kLgc3u8zJqTGOXNcGezlYM9L/pkIB7iW2PbYZMo5wa4Odp/RFF6Ea4N9IrHMLHhK4qpImDaE0vOXdEvNWJfq6egEqggHWzFwWtIPc/o4WOq5bl+jMWBXJf2O9Hurye/j0GB/BrvJZ0xJpyMkxt6/SLxfLt6m/K8ujRMqe0rcEKAzu/Pfbn6uS3nUbzk86StSmgmB9IGjEvUQ7rwhk4c7kOsbKOmWmrEu1dPRNyXhACvKYvB+ptP72EbiNSy5FgYIp7VQjocYx/cS49hZox3xQjICctKP2EIOlka72dMQZnujAVppWSfPOycak4HlwqTXQhzHC0FIkXuxhtBxkkRJt9SMdamejs4WHsG/pacm/Rin98Gya5fzPjoN6WEniTMUdU/b8Urp/mhferEAR065vkOrdU6W8Fw7WObR/V7AQ2j1g8wu3IG+vsnp4/DX+bTS0TVGZGmxnJV0Hr4Gds73ejGR21j8IfkG9sHMTDD9vky+ZCmdjkgw+6CX6v9UYv4NEl9c/h+0pETU3nKaQp51zneTlgOdM+Q+2OQwo88y7Cn1TUm31Ix1qZ6Ovl0S/Btas1tXCPD9Em1jMer5yqRVq60/B0sHdQ4N9pXS/Zmd0c9wOrEc+jNOR/PxOtrbJk1fKuRZ5+QoLtcOHZdbfEYBnUEf8hkTwCYq1ya00oqg1Iz1oPoROZuyPJp0i+1kZb3E+Miya7AbTZp6LjVp1Xz9k8AxCZuYBaePo3T/pyXqDzj9tqRbOJNDWxPsPaOjMbsrbIQU8qxz6geQQ4wG7PLRSzN4CTZV7PiJPSc9atOPKZ5cO71P1Iz1kPqzsyTpk0xaP/GtM5ouazmzsSqfp1aatIYS7G5nBc/ApqAWbSehguUEkwd7B7so2IlJOyLpQIyNxubRfrDga5Vef77EYzAF3W+IOPLxGuVyR0618Fwceb0jwx0cuD9tV65JmiXnE7VjXVP/iLslxgb8Ush/C91fYnxk0UHMmd+42O/X2MKS3PmBE7Hj/khi6PGxRGeyEDvTRk4dfje6HrthLF0s9fpi27M9ZiwGCV13rpTlGu6H+aVPnR9jHIZsRMfBUv+NDAuBcGjawkkGTk6/+Zk45xNQM9Y19Tf+R1zghcZ08D241hqNubJ2gDUajUaj0Wg0tjz+BsrizRhhR4iZAAAAAElFTkSuQmCC>

[image16]: <data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAGsAAAAXCAYAAAAMX7G2AAADs0lEQVR4Xu2YS6hOURTHlzcxMEDC4A7kMUEGEmIiSSnvQi6lGHgUSpFSCjOUMhQixYRSFAMpbwOilAzknZAkjzzX/1t73bvuunuf75zvyqO7f7X6zvqvvdc5Z+/v7L3OIcpkMplM5v/hCdtntp/BcPzW+O/YhrW0/v3gHBu9+A/Sj+0CyfVeY+vSNlzIJLbXJH2vsHVtG67xhq2ZrX+weSTzEEUnx7OVRN/iAxU454XAXJLcn3zgH2MIyXX2Dv6A4McG3bOf7YDxP5L0bTIa0PG3lnxIUpMFimJlKOrb5IU/BAa+mxcTvGc77rRbJKtQPXDvEyKaHxP4u0kmdrqLtSOWQNFY2ZvzpPL+DUaRPMlHfKAAXP8ip20LehFYOmPjmtJKE0ugpGLT2E6Q7HsHXQwMYvtK0ndWsBkmvoJtF9tJoylY52+T7BN1/2klQA5cB85Xhakk/aY4fXnQsb8UsZNtotNi4+n9QmIJsFZ/YftB7dfnZSTtRwd/cfCHtrSQwgGTCB3HsLUmvifEkN/ygu2M8c+zPTd+FfQ61/lASdaT9B/v9IVB90tcGWL3DO0h2z22y2zf2Lq3aWHQyboR7G7wz9pGhnEk8b5Gg4+TWPSmUvgLx94Qaw8Na3pZNpP0QRHTEXaQ5BnjdC2Olji9HjqudtwAtF7GR1EWG4caOlkeaCg769GDWpc8S9XJgn/H+Eosd4x9JO380tMoK0nyjXX6/KBXWaLxFKLPQB+IMIKkLarxdqQm6xWJrmWrZQNJ7AHbKpJB9zkamSwsAx687xXlUY6SVGlNTm8U3bP85OvyOtjpKbC3ob19eiyx4g3t73sRpCbrJomOPcmCpRJ6T6NhCfQ5FjjtujkGscl6bHwldX0p9AlDodIRcH/I00g1aPFtD5lj7FWI2weiT9AuGa2F1GBcJNFPOT02qDbH4fA7x2jAv5UjZicL7zSx64CGWFU2kfSd7QMVQP+9TovtKZhQVMAeX0wAqz1i+2B8MJMk/1Kn19CB9hUIbtJOwki2NcG3JxxOrfsK/o1aImMvgzY5+P5rhc+DjReafZJxwX5gqqLL8WofKEHsKYKPP6KCz092nBRU06p7U/ClAluJBePkx6q2vr9ke0ryvvSMZH+w4F0KyfFNTKs9XBza64lR4gL8+6+GY0VvFoYXRYBJxPcwnA+GYwvKde2T+lzVCFgWkXO7D9ThGNv38Gvv13KaZB9XsJ/5CVLzE9EcdLyi4De2b3da8H3P7reZTCaTyWQynY9fwKI25xakSvwAAAAASUVORK5CYII=>