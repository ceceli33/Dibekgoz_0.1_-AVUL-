# T32 development protocol — before dev comparison
T31 RET leads to T32 soft routing. New weights only in s32; parent T31 accepted == T28 byte check. Four fixed configurations (eta, share, selected-bin forgetting factor, temporary cap): A (1,.02,.97,.25), B (1,.05,.97,.25), C (.5,.05,.99,.25), D (1,.02,.99,.50). Selected reward only; context probability is predicted before reward; context Beta counts decayed to prior in selected bin only. Soft weights normalized selected Bernoulli likelihood to eta, then uniform fixed-share. Birth inserts 0.15 mass after T31 unchanged 96-round gate, old mass proportionately scaled. Two dev blocks with two roots each, seeds only 92553xxx and 92556xxx. 1536 train, 1024 mix, 512 each prior/stable/linearworld/fair null/.8/.2/context. Parent and non-discounted selected-bin Beta(1,1) ctxbase same seed & interaction budget. Independent null check starts at untrained init, 512 each.

Dev selection (predefined lexicographic):
1. Lowest count of root×null condition false permanent birth (at least one false new link).
2. Highest training count of roots with new main-effect bank connection.
3. Lowest sum of block-level mean gate shortfalls (reward fractions): max(0,parent_prior-.01−grow_prior), max(0,parent_stable-.01−grow_stable), max(0,ctxbase_ctx-.02−grow_ctx), max(0,.03−(grow_linear−parent_linear)), max(0,.02−(grow_mix−parent_mix)), max(0,mean fair temp ratio−.05).
4. Highest mean of mix and linear gains relative to parent (sum across blocks, equivalent averaging).
5. Earliest config A,B,C,D tie.
This dev score chooses the locked candidate only. Formal gates never changed. No official train/null/main/audit/red or T40 seed touched.

When routing weight is largest at context expert, A-return is not counted as old relationship recall (id=-2). During actual temporary mixture id=-1, never counts. All soft contributors use same context count/initial bank in same arm configuration; rollout resets routing weights uniformly but trained context counts and permanent bank preserved. Count 1 context expert in bank links; separately count 4 Beta count scalars, plus routing weights. The context-only baseline has exactly one 2-bin expert, 4 scalar counts. Formal old checkpoint and rollback remain untouched.
