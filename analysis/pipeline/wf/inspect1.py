import h5py, numpy as np, sys
base='/home/claude/repo_data/data/process/execution_inputs/'
def cs(ds): return ''.join(chr(int(c)) for c in np.array(ds).ravel())
f=base+sys.argv[1]
with h5py.File(f,'r') as h:
    refs=h['#refs#']; names=[k for k in refs.keys() if isinstance(refs[k],h5py.Group) and 'loading_data' in refs[k]]
    print('groups with loading_data:',len(names))
    g=refs[names[0]]
    def show(g,ind=''):
        for kk in g.keys():
            o=g[kk]
            if isinstance(o,h5py.Dataset):
                a=np.array(o)
                if o.dtype==np.uint16: print(ind+kk,'str',repr(cs(o))[:80])
                elif o.dtype==object or str(o.dtype).startswith('|O'): print(ind+kk,'ref',a.shape)
                else: print(ind+kk,a.shape,a.ravel()[:6], '...', a.ravel()[-3:])
            else:
                print(ind+kk,'/'); show(o,ind+'   ')
    show(g)
