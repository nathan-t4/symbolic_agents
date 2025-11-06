import { NextRequest, NextResponse } from 'next/server';
import { spawn } from 'child_process';

const serverProcesses = new Map<string, any>();

export async function POST(request: NextRequest) {
  try {
    const { action } = await request.json();

    if (action === 'start') {
      // Check if server is already running
      if (serverProcesses.has('fastapi')) {
        return NextResponse.json({ 
          status: 'running', 
          message: 'Server already running' 
        });
      }

      const pythonCmd = process.env.PYTHON_CMD || 'python3';
      const cwd = process.env.SERVER_CWD || process.cwd();

      // Pass environment variables to the spawned process (includes AGENT_TYPE if set)
      const serverProcess = spawn(pythonCmd, [
        '-m', 'uvicorn',
        'symbolic_agents.server:app',
        '--host', '0.0.0.0',
        '--port', '8000'
      ], {
        cwd: cwd,
        stdio: 'pipe',
        env: process.env, // Pass all environment variables including AGENT_TYPE
      });

      serverProcesses.set('fastapi', serverProcess);

      serverProcess.stdout.on('data', (data: Buffer) => {
        console.log(`FastAPI Server: ${data.toString()}`);
      });

      serverProcess.stderr.on('data', (data: Buffer) => {
        console.error(`FastAPI Server Error: ${data.toString()}`);
      });

      serverProcess.on('close', (code: number) => {
        console.log(`FastAPI Server process exited with code ${code}`);
        serverProcesses.delete('fastapi');
      });

      // Wait a bit for server to start
      await new Promise(resolve => setTimeout(resolve, 2000));

      return NextResponse.json({ 
        status: 'started', 
        message: 'Server starting...' 
      });
    } else if (action === 'stop') {
      const serverProcess = serverProcesses.get('fastapi');
      if (serverProcess) {
        serverProcess.kill();
        serverProcesses.delete('fastapi');
        return NextResponse.json({ 
          status: 'stopped', 
          message: 'Server stopped' 
        });
      }
      return NextResponse.json({ 
        status: 'not_running', 
        message: 'Server not running' 
      });
    }

    return NextResponse.json({ error: 'Invalid action' }, { status: 400 });
  } catch (error: any) {
    console.error('Server control error:', error);
    return NextResponse.json(
      { error: error.message || 'Failed to control server' },
      { status: 500 }
    );
  }
}

export async function GET() {
  const isRunning = serverProcesses.has('fastapi');
  return NextResponse.json({ 
    status: isRunning ? 'running' : 'stopped' 
  });
}

