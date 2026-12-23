# 압축 도구가 무늬 좌표(UV)를 지우지 않도록 1픽셀 그림을 붙인 재질
import bpy
def texmat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; im = bpy.data.images.new(name, 1, 1); im.pixels = [1, 1, 1, 1]; im.file_format = 'PNG'; im.pack(); n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im
    b = [x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'][0]; m.node_tree.links.new(n.outputs['Color'], b.inputs['Base Color']); return m
