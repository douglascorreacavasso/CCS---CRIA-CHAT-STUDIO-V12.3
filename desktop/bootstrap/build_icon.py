import struct,sys
from pathlib import Path
ico=Path(sys.argv[1]).read_bytes(); reserved,typ,n=struct.unpack_from('<HHH',ico);assert typ==1
entries=[struct.unpack_from('<BBBBHHII',ico,6+16*i) for i in range(n)]
# resource directory tree: RT_ICON (3), RT_GROUP_ICON (14); each name ID -> lang 1033 -> data entry.
lines=['.section .rsrc$01,"dr"','.p2align 2','root:']
def long(v):lines.append('.long '+str(v))
def short(v):lines.append('.short '+str(v))
def head(n):long(0);long(0);short(0);short(0);short(0);short(n)
def entry(i,label,dir=True):long(i);long(label+'-root'+('+0x80000000' if dir else ''))
head(2);entry(3,'icons');entry(14,'groups');lines.append('icons:');head(n)
for i in range(n):entry(i+1,f'iconlang{i}')
lines.append('groups:');head(1);entry(101,'grouplang')
for i in range(n):lines.append(f'iconlang{i}:');head(1);entry(1033,f'icondata{i}',False)
lines.append('grouplang:');head(1);entry(1033,'groupdata',False)
for i,e in enumerate(entries):
 lines.append(f'icondata{i}:');lines.append(f'.rva iconbytes{i}');long(e[6]);long(0);long(0)
lines.append('groupdata:');lines.append('.rva groupbytes');long(6+14*n);long(0);long(0)
lines.extend(['.section .rsrc$02,"dr"','.p2align 2','datastart:'])
for i,e in enumerate(entries):
 lines.append(f'iconbytes{i}:');lines.append('.byte '+','.join(str(x) for x in ico[e[7]:e[7]+e[6]]));lines.append('.p2align 2')
lines.append('groupbytes:');short(0);short(1);short(n)
for i,e in enumerate(entries):
 lines.append('.byte '+','.join(str(x) for x in e[:4]));short(e[4]);short(e[5]);long(e[6]);short(i+1)
lines.append('.p2align 2');Path(sys.argv[2]).write_text('\n'.join(lines)+'\n')
