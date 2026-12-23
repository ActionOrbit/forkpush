# Panda model provenance

The [Franka Emika Panda MJCF](https://github.com/google-deepmind/mujoco_menagerie/tree/fb36886b3023db08c198264e1e9956ab202c3e3b/franka_emika_panda) and collision meshes come from Google DeepMind's MuJoCo Menagerie, revision `fb36886b3023db08c198264e1e9956ab202c3e3b`. See the upstream [Apache 2.0 license](LICENSE).

For the headless simulator we removed visual-only mesh declarations and visual geoms from [panda.xml](panda.xml). The collision meshes are unchanged. The browser uses a separate [quantized visual model](../docs/panda.js) derived from the full Menagerie model.

[lab.py](../src/lab.py) builds the actual scene in memory, including the probe, table and planar block. It supplies the friction wrench at each physics step. Loading panda.xml alone gives the arm without the task.
