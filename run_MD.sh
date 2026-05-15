#!/usr/bin/env bash
set -e

source venv/bin/activate

LOG_NAME="log_run.txt"
CORE=2

ENVS=("STRICT")
DEADLINES=("MODERATE")
METHODS=("ILP")

SIZES=(MEDIUM)
METHOD_TYPES=(
  ITERATIVE_FAILURE
  PRIMARY_BACKUP_TWO_STEPS
  PRIMARY_BACKUP_ONE_STEP
)

PRS=(DISABLED NODE CORE DVFS)

for ENV in "${ENVS[@]}"; do
for DEADLINE in "${DEADLINES[@]}"; do
for METHOD in "${METHODS[@]}"; do
for SIZE in "${SIZES[@]}"; do
for METHOD_TYPE in "${METHOD_TYPES[@]}"; do

    case "$METHOD_TYPE" in

        ITERATIVE_FAILURE)
            BACKUPS=(0)
            VALID_PRS=(DISABLED NODE CORE DVFS)
            ;;

        PRIMARY_BACKUP_TWO_STEPS)
            BACKUPS=(1)
            VALID_PRS=(NODE CORE DVFS)
            ;;

        PRIMARY_BACKUP_ONE_STEP)
            BACKUPS=(1)
            VALID_PRS=(DISABLED)
            ;;

        PRIMARY_BACKUP_BUDDY_NODE_DEADLINE)
            BACKUPS=(1)
            VALID_PRS=(CORE DVFS)
            ;;

        PRIMARY_BACKUP_BUDDY_NODE_CORE)
            BACKUPS=(1)
            VALID_PRS=(NODE CORE DVFS)
            ;;

    esac


    for BACKUP in "${BACKUPS[@]}"; do
    for PR in "${VALID_PRS[@]}"; do
        echo "Started: $(date)" >> $LOG_NAME
        echo "Running MD: $ENV $SIZE $DEADLINE $METHOD $METHOD_TYPE $BACKUP $PR" >> $LOG_NAME
        GRB_LICENSE_FILE=/home/sajkh03/gurobi.lic chrt -f 99 taskset -c $CORE python3 MD_run.py "$ENV" "$SIZE" "$DEADLINE" "$METHOD" "$METHOD_TYPE" "$BACKUP" "$PR"
    done
    done

done
done
done
done
done