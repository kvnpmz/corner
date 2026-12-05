#!/usr/bin/env node
import WebSocket from 'ws';

const PORT = process.env.AGENTCRAFT_PORT || 7878;
const url = `ws://127.0.0.1:${PORT}`;
const cmd = process.argv.slice(2);
if (cmd.length === 0) {
  console.log('Usage: agentcraft-cli <command> [args]');
  console.log('Commands: goal <text>, message <agent|all> <text>, repo add <path>, pause <agent>, resume <agent>, stop <agent>, answer <decisionId> <option>, status');
  process.exit(0);
}

const ws = new WebSocket(url);
ws.on('open', () => {
  ws.send(JSON.stringify({ v:1, type:'hello', modVersion:'cli', protocol:1 }));
  let msg;
  switch (cmd[0]) {
    case 'goal': msg = { v:1, type:'goal.submit', text: cmd.slice(1).join(' ') }; break;
    case 'message': msg = { v:1, type:'user.message', to: cmd[1], text: cmd.slice(2).join(' ') }; break;
    case 'repo': if (cmd[1]==='add') msg = { v:1, type:'repo.add', path: cmd[2] }; break;
    case 'pause': msg = { v:1, type:'agent.action', agentId: cmd[1], action:'pause' }; break;
    case 'resume': msg = { v:1, type:'agent.action', agentId: cmd[1], action:'resume' }; break;
    case 'stop': msg = { v:1, type:'agent.action', agentId: cmd[1], action:'stop' }; break;
    case 'answer': msg = { v:1, type:'decision.answer', decisionId: cmd[1], option: cmd[2] }; break;
    default: console.error('Unknown command', cmd[0]); process.exit(1);
  }
  if (msg) ws.send(JSON.stringify(msg));
  setTimeout(()=>{ ws.close(); process.exit(0); }, 500);
});
ws.on('message', d => console.log(d.toString()));
ws.on('error', e => { console.error('Connection failed:', e.message); process.exit(1); });