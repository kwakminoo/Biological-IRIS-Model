"""IRIS neuron comparison | Synthetic short sequence pilot, January 2027.
Run with Python and CPU PyTorch (tested with 2.14.0+cpu, Python 3.13).
No inputs, downloads or writes. Timing depends on CPU load and implementation.
Each trial presents eight random 4-bit vectors with flags on steps 1 and 2.
Predict the first vector and its bitwise XOR with the second after 6 distractors.
Scores are per-bit % on 1,024 separate random sequences per seed.
All networks use dense connectivity. Reference graph costs are analytic only.
N = number of nodes. D = channels. B = number of disjoint input groups.
Negative B selects full vector transmission with dendritic branches.
BC projects each state to one learned scalar. BCfull sends all channels.
rankK adds group averaging then broadcasting to BCfull. This isolates information
width while leaving dense computation intact. It does not benchmark compression.
Parameter init and batch streams reset per trial. Final summaries are mean, sample SD.
Stored tensors are not peak memory. MAC counts omit elementwise ops and I/O.
Reference edge counts from Lin et al., Nature, doi:10.1038/s41586-024-07968-y.
"""
import torch as t, math, time, statistics as stats, json
from torch import nn
t.set_num_threads(2)
N = 32

class Net(nn.Module):

    def __init__(self, b, d):
        super().__init__()
        self.proj = None
        self.full = b < 0
        b = abs(b)
        self.b = b
        self.d = d
        self.input = nn.Linear(6, N)
        self.out = nn.Linear(N, 8)
        self.w = nn.Parameter(t.randn(N, N) / math.sqrt(N))
        self.alpha = nn.Parameter(t.zeros(N, d))
        if b > 1:
            self.mixb = nn.Parameter(t.randn(N, b, d) / math.sqrt(b))
        if d > 1:
            self.emit = nn.Parameter(t.randn(N, d) / math.sqrt(d))
            if b == 1 or self.full:
                self.mixd = nn.Parameter(t.randn(d, d) / math.sqrt(d))

    def forward(self, x):
        B = x.size(1)
        h = x.new_zeros(B, N, self.d)
        a = self.alpha.sigmoid()
        z = self.input(x)
        if self.b > 1:
            w = self.w.view(self.b, N // self.b, N)
        for u in z:
            h0 = h if self.d == 1 or self.full else (h * self.emit).sum(2, keepdim=True)
            if self.full:
                f = t.bmm((h if self.proj is None else h @ self.proj).transpose(1, 2).reshape(B * self.d, self.b, N // self.b).transpose(0, 1), w)
                r = (f.view(self.b, B, self.d, N).permute(1, 3, 0, 2).tanh() * self.mixb).sum(2) @ self.mixd
            elif self.b > 1:
                f = t.bmm(h0.view(B, self.b, N // self.b).transpose(0, 1), w).permute(1, 2, 0)
                r = (f.tanh().unsqueeze(3) * self.mixb).sum(2)
            elif self.d > 1:
                r = (h.transpose(1, 2) @ self.w).transpose(1, 2) @ self.mixd
            else:
                r = h0[:, :, 0].matmul(self.w).unsqueeze(2)
            h = h + a * ((r + u.unsqueeze(2)).tanh() - h)
        return self.out(h.squeeze(-1) if self.d == 1 else (h * self.emit).sum(2))

def data(n):
    x = t.randint(0, 2, (8, n, 6)).float() * 2 - 1
    x[:, :, 4:] = 0
    x[0, :, 4] = 1
    x[1, :, 5] = 1
    y = t.cat([x[0, :, :4] > 0, x[0, :, :4] != x[1, :, :4]], 1).float()
    return (x, y)
cases = [('A', 1, 1, 32), ('B', 4, 1, 32), ('C', 1, 8, 32), ('BC', 4, 8, 32), ('BCfull', -4, 8, 32), ('C4', 1, 4, 32), ('A40', 1, 1, 40), ('B36', 4, 1, 36), ('BC24', 4, 8, 24)] + [('rank' + str(k), -4, 8, 32) for k in [1, 2, 4, 8]]
print(t.__version__, 'CPU, 2 threads')
print('seed, model, [params, recall100, xor100, recall300, xor300, milliseconds_per_step]')
results = {}
for seed in [101, 102, 103]:
    t.manual_seed(seed)
    tx, ty = data(1024)
    batches = [data(64) for _ in range(300)]
    for name, b, d, N in cases:
        t.manual_seed(seed + 1000)
        model = Net(b, d)
        if name.startswith('rank'):
            rank = int(name[4:])
            Q = t.eye(rank).repeat_interleave(8 // rank, dim=0)
            model.proj = Q @ Q.T * (rank / 8)
        opt = t.optim.Adam(model.parameters(), lr=0.01)
        loss = nn.BCEWithLogitsLoss()
        v = [sum((p.numel() for p in model.parameters()))]
        timer = 0
        for i, (x, y) in enumerate(batches):
            start = time.perf_counter()
            opt.zero_grad(set_to_none=True)
            pred = model(x)
            l = loss(pred, y)
            l.backward()
            opt.step()
            if i >= 10:
                timer += time.perf_counter() - start
            if i + 1 in [100, 300]:
                with t.no_grad():
                    correct = ((model(tx) > 0) == ty.bool()).float()
                    v.extend([round(float(100 * z.mean()), 2) for z in correct.chunk(2, 1)])
        v.append(round(1000 * timer / 290, 3))
        results.setdefault(name, []).append(v)
        print(seed, name, v, flush=True)
for key, vals in results.items():
    print(key, [(round(stats.mean(c), 2), round(stats.stdev(c), 2)) for c in zip(*vals)])
print('Unique tensors saved by autograd (KiB, excluding parameter/input/target storage)')
for name, b, d, N in [('A', 1, 1, 32), ('B', 4, 1, 32), ('C4', 1, 4, 32), ('C', 1, 8, 32), ('BC', 4, 8, 32), ('BCfull', -4, 8, 32)]:
    model = Net(b, d)
    x, y = data(64)
    ignored = {p.untyped_storage().data_ptr() for p in [x, y, *model.parameters()]}
    for i in range(3):
        sizes = {}

        def pack(a):
            v = a.untyped_storage()
            if v.data_ptr() not in ignored:
                sizes[v.data_ptr()] = v.nbytes()
            return a
        with t.autograd.graph.saved_tensors_hooks(pack, lambda a: a):
            loss = nn.BCEWithLogitsLoss()(model(x), y)
        loss.backward()
    print(name, round(sum(sizes.values()) / 1024, 1))
print('Reference sparse graph. Name, main MACs per step, BF16 state MiB, 4 x 128 stored states GiB')
n, e = (127978, 2613129)
for name, b, d, _ in cases[:6]:
    mac = e * (d if b <= 1 else 1) + n * ((d * d if b <= 1 and d > 1 else 0) + (abs(b) * d if abs(b) > 1 else 0) + (d if b > 1 and d > 1 else 0))
    print(name, mac, round(n * d * 2 / 2 ** 20, 3), round(n * d * 2 * 4 * 128 / 2 ** 30, 3))
