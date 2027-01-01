# Charts and data

- Show the actual value, not only the difference. Get units and suffixes right.
- Make every chart answer a clear question and show a clear takeaway, and remove any chart that does not.
- Show a few totals as plain large numbers instead of a chart. (A chart for a couple of numbers adds space and text without helping interpretation.)
- Bind chart colors to theme tokens so they switch when the theme changes. (Chart colors did not update when the theme changed.)
- Use a real chart library for data charts, not hand-drawn SVG shapes.
- Offer chart types that fit the data. Show more data across time with colors and categories.
- Lead with key numbers that are not already shown elsewhere on the dashboard.
- Never add decorative shapes that look like data bars or controls. (Unlabeled blue bars looked like data or a clickable element, which confused users.)
- Place data labels so they do not distort the visual height of bars. (Labels placed outside bars can make a value look less than double another.)
- Limit multi-series bar charts, because more series make each one harder to read. (Too many series hide the insight.)
- Order bar categories so the comparison the audience needs is easiest to make. (Bar spacing groups bars, so category order changes how they read.)
- Use a slopegraph to compare two points across categories, and a waterfall chart to show a start, changes, and an end. (Each chart type fits a specific comparison.)
- Show in the table below a chart the same data columns that the chart shows. (A table that is missing columns does not match the chart above it.)
- Show change from the previous value with an up or down arrow icon, not text. (A small icon reads faster than a word and sits beside the figure.)
- Add a sparkline with historical data to stat cards. (Trends show how a number changes, not only its current value.)
- Export chart bars and graphic lines as SVG, not raster images. (Vector lines stay sharp at any size.)
- Use a variety of chart types in data views. (A varied set of charts gives a clearer picture of the data.)
- Make charts in AI responses exportable. (Generated charts must be usable outside the chat, not only viewed inline.)
