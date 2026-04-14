#!/usr/bin/env bash
set -e

source venv/bin/activate

ENVS=("STRICT")
DEADLINES=("TIGHT")
METHODS=("ILP")

SIZES=(MEDIUM)
METHOD_TYPES=(
  ITERATIVE_FAILURE
  PRIMARY_BACKUP_TWO_STEPS
  PRIMARY_BACKUP_ONE_STEP
  PRIMARY_BACKUP_BUDDY_NODE_DEADLINE
  PRIMARY_BACKUP_BUDDY_NODE_CORE
)

PRS=(DISABLED NODE CORE DVFS)

for ENV in "${ENVS[@]}"; do
for DEADLINE in "${DEADLINES[@]}"; do
for METHOD in "${METHODS[@]}"; do
for SIZE in "${SIZES[@]}"; do
for METHOD_TYPE in "${METHOD_TYPES[@]}"; do

    case "$METHOD_TYPE" in

        ITERATIVE_FAILURE)
            BACKUPS=(0)   # skip BACKUP=1 entirely
            VALID_PRS=(DISABLED NODE CORE DVFS)
            ;;

        PRIMARY_BACKUP_TWO_STEPS)
            BACKUPS=(1)
            VALID_PRS=(NODE CORE DVFS)   # skip DISABLED
            ;;

        PRIMARY_BACKUP_ONE_STEP)
            BACKUPS=(1)
            VALID_PRS=(DISABLED NODE CORE DVFS)
            ;;

        PRIMARY_BACKUP_BUDDY_NODE_DEADLINE)
            BACKUPS=(0)
            VALID_PRS=(CORE DVFS)   # skip DISABLED, NODE
            ;;

        PRIMARY_BACKUP_BUDDY_NODE_CORE)
            BACKUPS=(0)
            VALID_PRS=(DISABLED NODE CORE DVFS)
            ;;

    esac

    for BACKUP in "${BACKUPS[@]}"; do
    for PR in "${VALID_PRS[@]}"; do

        echo "Running: $ENV $SIZE $DEADLINE $METHOD $METHOD_TYPE $BACKUP $PR"
        python3 SDE_run.py "$ENV" "$SIZE" "$DEADLINE" "$METHOD" "$METHOD_TYPE" "$BACKUP" "$PR"

    done
    done

done
done
done
done
done