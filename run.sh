#!/bin/bash

LOGFILE="combinations_log.txt"
> "$LOGFILE"  # Clear previous log file

sys_archs=("SAME" "ADD_EDGE")
envs=("STRICT" "RELAXED")
deadlines=("LOOSE" "MODERATE" "TIGHT")
deadline_types=("CONST" "DYNAMIC")
methods=("ILP" "SAST")
graph_sizes=("SMALL" "MEDIUM" "LARGE")

for opt1 in "${sys_archs[@]}"; do
  for opt2 in "${envs[@]}"; do
    for opt3 in "${deadlines[@]}"; do
      for opt4 in "${deadline_types[@]}"; do
        for opt5 in "${methods[@]}"; do
          echo "Running: python3 SDE_run.py $opt1 $opt2 $opt3 $opt4 $opt5" | tee -a "$LOGFILE"
          python3 SDE_run.py "$opt1" "$opt2" "$opt3" "$opt4" "$opt5"
          if [ $? -eq 0 ]; then
              echo "SDE_run Success: $opt1 $opt2 $opt3 $opt4 $opt5" | tee -a "$LOGFILE"
          else
              echo "SDE_run Failed:  $opt1 $opt2 $opt3 $opt4 $opt5" | tee -a "$LOGFILE"
          fi
          echo "Running: python3 ITG_run.py $opt1 $opt2 $opt3 $opt4 $opt5 0 10" | tee -a "$LOGFILE"
          python3 ITG_run.py "$opt1" "$opt2" "$opt3" "$opt4" "$opt5" 0 10
          if [ $? -eq 0 ]; then
              echo "ITG_run Success: $opt1 $opt2 $opt3 $opt4 $opt5" | tee -a "$LOGFILE"
          else
              echo "ITG_run Failed:  $opt1 $opt2 $opt3 $opt4 $opt5" | tee -a "$LOGFILE"
          fi
          echo "Running: python3 CoT_run.py $opt1 $opt2 $opt3 $opt4 $opt5 0 10" | tee -a "$LOGFILE"
          python3 CoT_run.py "$opt1" "$opt2" "$opt3" "$opt4" "$opt5" 0 10
          if [ $? -eq 0 ]; then
              echo "CoT_run Success: $opt1 $opt2 $opt3 $opt4 $opt5" | tee -a "$LOGFILE"
          else
              echo "CoT_run Failed:  $opt1 $opt2 $opt3 $opt4 $opt5" | tee -a "$LOGFILE"
          fi
          for opt6 in "${graph_sizes[@]}"; do
            echo "Running: python3 RD_run.py $opt1 $opt2 $opt3 $opt4 $opt5 $opt6 0 10" | tee -a "$LOGFILE"
            python3 RD_run.py "$opt1" "$opt2" "$opt3" "$opt4" "$opt5" "$opt6" 0 10
            if [ $? -eq 0 ]; then
                echo "RD_run Success: $opt1 $opt2 $opt3 $opt4 $opt5" | tee -a "$LOGFILE"
            else
                echo "RD_run Failed:  $opt1 $opt2 $opt3 $opt4 $opt5" | tee -a "$LOGFILE"
            fi
          done
          echo "----------------------------------------" >> "$LOGFILE"
        done
      done
    done
  done
done
