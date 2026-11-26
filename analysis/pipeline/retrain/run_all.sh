#!/usr/bin/env bash
# Refit the rank-30 bases and retrain PCA+MLP (5 seeds) and DeepONet (1 seed) on the MPDs reassembled with the Widom K(0) (repo_v14c).
CODE=/home/claude/x/v14/retrain/code; DATA=/home/claude/repo_v48/netdata
cd /home/claude/x/v14/c/retrain
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for g in CH4 N2 CO2; do
  s=$(date +%s)
  python3 -I $CODE/fit_masked_low_rank_logged.py --data $DATA/$g --ranks 30 --max-iterations 1000000 --tolerance 1e-6 --output fits/$g > logs/fit_$g.log 2>&1
  echo "FIT GAS=$g EXIT=$? WALL_S=$(( $(date +%s) - s ))"
  for seed in 42 43 44 45 46; do
    s=$(date +%s)
    python3 -I $CODE/train_masked_pca_mlp.py --data $DATA/$g --low-rank-model fits/$g/rank_30/masked_low_rank_model.npz \
      --coefficients fits/$g/rank_30/latent_coefficients.csv --output runs/pca_mlp/seed$seed/$g \
      --hidden 256 128 64 --dropout 0.1 --lr 1e-3 --weight-decay 0.0 --epochs 1000 --patience 200 --batch-size 64 --log-interval 100 --seed $seed --device cpu > logs/pcamlp_${g}_seed$seed.log 2>&1
    echo "PCAMLP GAS=$g SEED=$seed EXIT=$? WALL_S=$(( $(date +%s) - s ))"
  done
  s=$(date +%s)
  python3 -I $CODE/train_deeponet_absolute_n.py --data $DATA/$g --output runs/deeponet/$g --epochs 1000 --patience 200 --log-interval 100 --batch-size 64 \
    --lr 1e-3 --weight-decay 0.0 --p 64 --hidden-dim 128 --seed 42 --device cpu > logs/deeponet_$g.log 2>&1
  echo "DEEPONET GAS=$g EXIT=$? WALL_S=$(( $(date +%s) - s ))"
done
echo ALL_DONE
