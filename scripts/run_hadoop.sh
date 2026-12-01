#!/usr/bin/env bash
set -e

HDFS_INPUT_DIR="/user/bigdata/duplicate_detection/input"
HDFS_OUTPUT_DIR="/user/bigdata/duplicate_detection/output"

echo "1. Uploading dataset to HDFS..."
hdfs dfs -mkdir -p $HDFS_INPUT_DIR
hdfs dfs -put -f data/customers_large.csv $HDFS_INPUT_DIR/

echo "2. Removing old HDFS output directory if present..."
hdfs dfs -rm -r -f $HDFS_OUTPUT_DIR

echo "3. Running Hadoop Streaming MapReduce Job with Combiner & Compression..."
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -D mapreduce.job.name="Duplicate_Record_Detection_MapReduce" \
  -D mapreduce.job.reduces=4 \
  -D mapreduce.map.output.compress=true \
  -D mapreduce.map.output.compress.codec=org.apache.hadoop.io.compress.GzipCodec \
  -D mapreduce.output.fileoutputformat.compress=true \
  -D mapreduce.output.fileoutputformat.compress.codec=org.apache.hadoop.io.compress.GzipCodec \
  -files mapreduce/mapper.py,mapreduce/combiner.py,mapreduce/reducer.py \
  -mapper "python3 mapper.py" \
  -combiner "python3 combiner.py" \
  -reducer "python3 reducer.py" \
  -input $HDFS_INPUT_DIR/customers_large.csv \
  -output $HDFS_OUTPUT_DIR

echo "4. Fetching and decompressing results from HDFS..."
mkdir -p output/hdfs_result
hdfs dfs -text $HDFS_OUTPUT_DIR/part-* > output/hdfs_result/final_mapreduce_output.tsv
echo "Done! Output saved to output/hdfs_result/final_mapreduce_output.tsv"