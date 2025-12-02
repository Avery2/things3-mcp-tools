#!/usr/bin/env node
/**
 * Things3 + Notion MCP Server
 *
 * A script-manifest driven MCP server that exposes Things3 and Notion integration tools.
 * Reads tool definitions from tools-manifest.json and dynamically creates MCP tools
 * that execute Python scripts with proper argument mapping.
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { CallToolRequestSchema, ListToolsRequestSchema } from '@modelcontextprotocol/sdk/types.js';
import { spawn } from 'child_process';
import { readFileSync, existsSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join, resolve } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

// Load tools manifest
const manifestPath = join(__dirname, 'tools-manifest.json');
let manifest;

try {
  const manifestData = readFileSync(manifestPath, 'utf8');
  manifest = JSON.parse(manifestData);
} catch (error) {
  console.error('Failed to load tools manifest:', error);
  process.exit(1);
}

// Load personal taxonomy for enriching tool descriptions
function loadPersonalTaxonomy() {
  try {
    const taxonomyPath = join(__dirname, '../../private-prefs/personal-taxonomy.json');
    if (existsSync(taxonomyPath)) {
      const taxonomyData = readFileSync(taxonomyPath, 'utf8');
      return JSON.parse(taxonomyData);
    }
  } catch (error) {
    console.error('Note: Could not load personal taxonomy:', error.message);
  }
  return null;
}

// Enrich tool descriptions with personal context
function enrichToolDescriptions(tools, taxonomy) {
  if (!taxonomy?.things3) return tools;

  const workTag = taxonomy.things3.work_classification?.work_tag;
  const workAreas = taxonomy.things3.work_classification?.work_areas || [];
  const highPriorityMin = taxonomy.things3.priority_system?.priority_levels?.high?.range?.[0];

  return tools.map(tool => {
    if (tool.name === 'read_tasks') {
      let enrichedDescription = tool.description;

      if (workTag || workAreas.length > 0 || highPriorityMin) {
        enrichedDescription += ` Personal context: `;
        const contextParts = [];
        if (workTag) contextParts.push(`work tag '${workTag}'`);
        if (workAreas.length > 0) contextParts.push(`work areas [${workAreas.join(', ')}]`);
        if (highPriorityMin) contextParts.push(`high priority ${highPriorityMin}+`);
        enrichedDescription += contextParts.join(', ') + '.';
      }

      return { ...tool, description: enrichedDescription };
    }
    return tool;
  });
}

const personalTaxonomy = loadPersonalTaxonomy();

// Filter to only enabled tools and enrich with personal context
const enabledTools = enrichToolDescriptions(
  manifest.tools.filter(tool => tool.enabled),
  personalTaxonomy
);

/**
 * Convert JSON arguments to command line arguments for Python scripts
 */
function buildCliArgs(toolConfig, args) {
  const cliArgs = [];

  // Add positional arguments if any (based on required fields)
  const required = toolConfig.inputSchema.required || [];
  for (const field of required) {
    if (args[field] !== undefined) {
      cliArgs.push(args[field]);
    }
  }

  // Add optional arguments as flags
  for (const [key, value] of Object.entries(args)) {
    if (required.includes(key)) continue; // Skip positional args

    if (value !== undefined && value !== null) {
      if (Array.isArray(value)) {
        // Handle array arguments (like tags)
        cliArgs.push(`--${key.replace(/_/g, '-')}`);
        cliArgs.push(...value);
      } else if (typeof value === 'boolean' || value === 'true' || value === 'false') {
        // Handle boolean flags (both actual booleans and string representations)
        const boolValue = value === true || value === 'true';
        if (boolValue) {
          cliArgs.push(`--${key.replace(/_/g, '-')}`);
        }
      } else {
        // Handle string/number arguments
        cliArgs.push(`--${key.replace(/_/g, '-')}`);
        cliArgs.push(String(value));
      }
    }
  }

  // Always request JSON output
  cliArgs.push('--json');

  return cliArgs;
}

/**
 * Execute a Python script and return the result
 */
async function executeScript(scriptPath, args) {
  return new Promise((resolve, reject) => {
    const child = spawn('python3', [scriptPath, ...args], {
      stdio: ['ignore', 'pipe', 'pipe'],
      cwd: dirname(scriptPath)
    });

    let stdout = '';
    let stderr = '';

    child.stdout.on('data', (data) => {
      stdout += data.toString();
    });

    child.stderr.on('data', (data) => {
      stderr += data.toString();
    });

    child.on('close', (code) => {
      if (code === 0) {
        try {
          const result = JSON.parse(stdout);
          resolve({
            success: true,
            result: result,
            raw_output: stdout
          });
        } catch (parseError) {
          // Fallback to plain text if JSON parsing fails
          resolve({
            success: true,
            result: { output: stdout },
            raw_output: stdout
          });
        }
      } else {
        reject(new Error(`Script exited with code ${code}: ${stderr || stdout}`));
      }
    });

    child.on('error', (error) => {
      reject(new Error(`Failed to execute script: ${error.message}`));
    });
  });
}

// Create and configure the MCP server
const server = new Server(
  {
    name: 'things3-notion-mcp',
    version: '1.0.0'
  },
  {
    capabilities: {
      tools: {}
    }
  }
);

// Handle tool listing
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: enabledTools.map(tool => ({
      name: tool.name,
      description: tool.description,
      inputSchema: tool.inputSchema
    }))
  };
});

// Handle tool execution
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  // Find the tool configuration
  const toolConfig = enabledTools.find(tool => tool.name === name);
  if (!toolConfig) {
    throw new Error(`Unknown tool: ${name}`);
  }

  // Check if tool is disabled (shouldn't happen due to filtering, but safety check)
  if (!toolConfig.enabled) {
    throw new Error(`Tool ${name} is currently disabled`);
  }

  try {
    // Resolve script path relative to this server file
    const scriptPath = resolve(__dirname, toolConfig.script);

    // Build command line arguments
    const cliArgs = buildCliArgs(toolConfig, args || {});

    // Execute the script
    const result = await executeScript(scriptPath, cliArgs);

    // Return result as MCP tool response
    return {
      content: [
        {
          type: 'text',
          text: JSON.stringify(result.result, null, 2)
        }
      ]
    };

  } catch (error) {
    return {
      content: [
        {
          type: 'text',
          text: JSON.stringify({
            success: false,
            error: error.message,
            tool: name
          }, null, 2)
        }
      ],
      isError: true
    };
  }
});

// Start the server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);

  // Log startup info to stderr so it doesn't interfere with MCP protocol
  console.error('Things3 + Notion MCP Server started');
  console.error(`Loaded ${enabledTools.length} enabled tools: ${enabledTools.map(t => t.name).join(', ')}`);
}

main().catch((error) => {
  console.error('Server failed to start:', error);
  process.exit(1);
});