# Chart Blocks for OOMOL

A comprehensive collection of chart visualization blocks for OOMOL workflows, built with Python and Plotly.

## 📊 Available Chart Blocks

### P0 - Core Chart Blocks (Implemented)

1. **chart-generator** - Smart Chart Generator
   - Automatically recommends the best chart type based on data characteristics
   - Supports: auto, bar, line, pie, scatter, area charts
   - Features: theme support, multiple output formats (HTML, PNG, SVG, JSON)

2. **chart-bar** - Bar/Column Chart
   - Create vertical or horizontal bar charts
   - Features: sorting, top-N filtering, value labels, grouping
   - Use cases: category comparison, rankings, sales by region

3. **chart-line** - Line Chart
   - Display trends and time series data
   - Features: smooth curves, trend lines, area fill, markers
   - Use cases: time series, performance tracking, growth trends

4. **chart-pie** - Pie/Donut Chart
   - Show proportions and percentages
   - Features: donut mode, auto-merge small slices, percentage labels
   - Use cases: market share, distribution analysis, composition

5. **chart-scatter** - Scatter/Bubble Chart
   - Analyze correlations between variables
   - Features: trend lines, correlation coefficient, bubble sizing, color grouping
   - Use cases: correlation analysis, clustering, anomaly detection

## 🎯 Features

- **Intelligent Recommendations**: Auto-detect data patterns and suggest optimal chart types
- **Multiple Output Formats**: HTML (interactive), PNG, SVG, JSON
- **Theme Support**: Default, dark, light, colorful themes
- **Interactive Charts**: Zoom, pan, hover tooltips (HTML output)
- **Statistical Analysis**: Trend lines, correlation coefficients, regression
- **Flexible Configuration**: Extensive customization options for each chart type

## 📦 Technology Stack

- **Python 3.11+**
- **Plotly 6.5+** - Interactive charting library
- **Pandas 2.3+** - Data manipulation
- **Scipy 1.17+** - Statistical analysis
- **Kaleido 1.2+** - Static image export

## 🚀 Quick Start

### 1. Install Dependencies

```bash
poetry add plotly kaleido pandas numpy scipy
poetry install --no-root
```

### 2. Use in OOMOL Workflows

Example: Create a bar chart from sales data

```yaml
nodes:
  - node_id: bar#1
    task: self::chart-bar
    inputs_from:
      - handle: data
        value:
          - {"region": "North", "sales": 125000}
          - {"region": "South", "sales": 98000}
          - {"region": "East", "sales": 142000}
      - handle: category
        value: "region"
      - handle: value
        value: "sales"
      - handle: title
        value: "Sales by Region"
      - handle: sortBy
        value: "value"
      - handle: sortOrder
        value: "desc"
```

## 📚 Block Documentation

### Chart Generator

**Path**: `tasks/chart-generator`

**Inputs**:
- `data` (required): Array of objects
- `chartType`: "auto" | "bar" | "line" | "pie" | "scatter" (default: "auto")
- `x`, `y`: Field names for axes
- `title`: Chart title
- `outputFormat`: "html" | "png" | "svg" | "json" (default: "html")
- `width`, `height`: Dimensions in pixels
- `theme`: "default" | "dark" | "light" | "colorful"

**Outputs**:
- `chartType`: Actual chart type used
- `filePath`: Output file path
- `success`: Boolean
- `recommendation`: AI recommendation reason
- `metadata`: Chart metadata (size, data points, etc.)

### Bar Chart

**Path**: `tasks/chart-bar`

**Key Features**:
- Vertical/horizontal orientation
- Sorting by value or category
- Top-N filtering
- Value labels on bars
- Multiple series support

### Line Chart

**Path**: `tasks/chart-line`

**Key Features**:
- Smooth curves (spline interpolation)
- Show/hide data points
- Trend line with linear regression
- Area fill option

### Pie Chart

**Path**: `tasks/chart-pie`

**Key Features**:
- Pie or donut mode
- Auto-merge small slices into "Others"
- Percentage and value labels
- Exploded slices

### Scatter Chart

**Path**: `tasks/chart-scatter`

**Key Features**:
- Bubble chart support (size encoding)
- Color grouping
- Trend line with regression
- Correlation coefficient display
- Pearson correlation with p-value

## 🧪 Demo Flows

### Test Bar Chart
**Path**: `flows/test-bar-chart`

Simple test demonstrating bar chart creation with sample product sales data.

### Demo Charts (Comprehensive)
**Path**: `flows/demo-charts`

Comprehensive demonstration including:
- Bar chart: Sales by region
- Line chart: Revenue trend with trend line
- Pie chart: Market share (donut mode)
- Scatter chart: Age vs income correlation

## 📈 Intelligent Chart Recommendations

The `chart-generator` block uses these rules:

1. **Time Series Data** → Line Chart
   - Detects date/time fields on X-axis

2. **Categorical + Numerical** → Bar Chart
   - Category field + numeric values

3. **Percentage Data** → Pie Chart
   - Values sum to ~100%

4. **Two Numerical Variables** → Scatter Plot
   - Both X and Y are numeric

5. **Default** → Bar Chart
   - General-purpose visualization

## 🎨 Theme Options

All chart blocks support themes:

- **default**: Clean white background (plotly_white)
- **dark**: Dark theme for presentations (plotly_dark)
- **light**: Minimal light theme
- **colorful**: Vibrant seaborn-style

## 📤 Output Formats

- **HTML**: Interactive charts with zoom, pan, hover tooltips
- **PNG**: Static raster images for reports
- **SVG**: Vector graphics for high-quality printing
- **JSON**: Plotly configuration for custom processing

## 🔜 Future Enhancements (P1 & P2)

### P1 - Advanced Charts
- Heatmap (correlation matrices, time heatmaps)
- Box plot (distribution analysis)
- Histogram (frequency distribution)
- Area chart (stacked trends)
- Combo chart (dual-axis, bar+line)

### P2 - Professional Charts
- Waterfall chart (financial analysis)
- Radar chart (multi-dimensional comparison)
- Treemap (hierarchical data)
- Sankey diagram (flow visualization)
- Gauge chart (KPI monitoring)

## 🤝 Contributing

When adding new chart blocks:

1. Follow the naming convention: `chart-{type}`
2. Use Plotly for consistency
3. Include comprehensive error handling
4. Support multiple output formats
5. Add parameter validation
6. Include demo flows

## 📄 License

This project follows the OOMOL package structure and conventions.

## 📞 Support

For issues or questions about these chart blocks, please refer to the CHART_BLOCKS_DESIGN.md design document.
