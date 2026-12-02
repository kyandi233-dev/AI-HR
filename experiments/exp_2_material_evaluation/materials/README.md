# Material snapshots

当前材料目录与实验批次同名：

| 目录 | 实际用途 |
|---|---|
| care_pilot001_20261202/ | pilot001使用的前三条材料；16个文件 |
| care_pilot002_20261202/ | pilot002使用的全量材料快照；109个文件，批次配置选取剩余31条 |

`locations.json`只负责将已记录的版本标识映射到实际目录。pilot001原来记录的标识是`care_20261202`，该标识和所有文件摘要保持不变，因此原调用、结果与续跑仍可逐字核验。

最初未执行的全量方案已与两份旧配置一起放入`../archive/unused_care_plan/`。其材料不再与当前两批并列。新快照使用与run_id一致的名称。

材料文件及manifest均保持原始字节；本次只调整位置。移动映射、身份核对和恢复备份见`../archive/unused_care_plan/layout_migration.json`。
