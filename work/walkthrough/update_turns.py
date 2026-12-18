from pathlib import Path
p=Path('../../outputs/WiFi_Vision_Skeleton/walk_controls.html')
s=Path('before-turns.html').read_text()
assert p.read_text()==s
svg=Path('turns.svg').read_text()
svg=svg.replace('</svg>', ''' <text x="34" y="107" fill="#8decd9" font-size="17" letter-spacing="1.3" id="wcFrom">FROM THE ROOM</text>
 <text x="34" y="142" font-size="17" fill="#c4dae6" id="wcFromHint">Face the terrace first</text>
''')
s=s[:s.index('<svg xmlns="http://www.w3.org/2000/svg"')]+svg+s[s.index(' <g id="wcChosenPoint"'):]
s=s.replace('     <details class="walkthrough">','     <details class="walkthrough">')
a=s.index('      <summary>Walkthrough landmarks')
b=s.index('     </details>',a)
s=s[:a]+'''      <summary>Walkthrough · Room to stairs</summary>
      <div><time>Start</time><span>Leave the PC room facing the open terrace.</span></div>
      <div><time>1</time><span>Turn left and walk along the terrace.</span></div>
      <div><time>2</time><span>Turn left again and walk to the next corner.</span></div>
      <div><time>3</time><span>Turn right and walk straight toward the stairs.</span></div>
      <div><time>00:23</time><span>Downstairs router, identified in the narration.</span></div>
      <div><time>00:27</time><span>Return upstairs. From the top of the stairs, turn left, right, then right into the room.</span></div>
      <small>Turns follow your description. Distances and the lower route are approximate. Times refer to the video.</small>
'''+s[b:]
s=s.replace('  if(plan.dataset.way!==way)plan.dataset.way=way;',"""  if(plan.dataset.way!==way){
   plan.dataset.way=way;
   const back=way==='up';
   write('wcFrom',back?'FROM THE STAIRS':'FROM THE ROOM');
   write('wcFromHint',back?'Walk past the top step':'Face the terrace first');
   const turns=back?['Right','Right','Left']:['Left','Left','Right'];
   turns.forEach((label,i)=>{
    write('wcTurn'+(i+1),String(back?3-i:i+1));
    write('wcTurnLabel'+(i+1),label);
   });
  }""")
s=s.replace('router:[76,311],base:[76,266],stairs:[76,196],landing:[164,131],hall:[302,131],door:[446,170]', 'router:[65,310],base:[118,310],stairs:[174,310],landing:[244,310],hall:[428,120],door:[532,178]')
s=s.replace('Halfway between the two doors, along the terrace wall.', 'On the straight stretch between the first and second left turns after leaving your room.').replace('On the flat area beside the stairwell door, away from the edge.', 'After the right turn, on level ground before the stairs. Stay away from the edge.')
s=s.replace('On the terrace just outside the PC room.', 'Just outside the room, facing the open terrace.')
s=s.replace('The dashed section is approximate.', 'The dashed route downstairs and distances are approximate.')
s=s.replace('Walk past the top step','Face away from stairs')
p.write_text(s)
