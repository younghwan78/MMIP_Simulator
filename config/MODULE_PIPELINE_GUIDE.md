# Module Pipeline Configuration Guide

## New IP-Grouped Structure

The scenario configuration now supports **IP-grouped module pipelines** to clearly distinguish modules across different IP blocks.

### Structure

```json
{
  "pipeline": [
    // IP-level connections
  ],
  "module_pipelines": {
    "IP_NAME_1": [
      // Module connections within IP_NAME_1
    ],
    "IP_NAME_2": [
      // Module connections within IP_NAME_2
    ]
  }
}
```

### Benefits

1. **Clear Separation**: Each IP's modules are grouped together
2. **No Name Conflicts**: Modules with same names in different IPs won't conflict
3. **Scalability**: Easy to add modules to any IP
4. **Readability**: Clear parent-child relationship in configuration

### Example

```json
{
  "pipeline": [
    {"src": "CSIS", "dst": "BYRP"},
    {"src": "BYRP", "dst": "RGBP"}
  ],
  "module_pipelines": {
    "CSIS": [
      {"src": "DC-PHY", "dst": "CSIS LINK"},
      {"src": "CSIS LINK", "dst": "CSIS cout"}
    ],
    "BYRP": [
      {"src": "BayerDNS", "dst": "BayerCrop"},
      {"src": "BayerCrop", "dst": "BayerScaler"}
    ]
  }
}
```

This configuration creates:
- 2 IP-level connections (blue arrows)
- 2 module connections within CSIS (orange arrows)
- 2 module connections within BYRP (orange arrows)
