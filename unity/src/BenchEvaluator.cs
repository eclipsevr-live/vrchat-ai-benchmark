// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;
using VRC.SDK3.Avatars.Components;
using VRC.SDK3.Avatars.ScriptableObjects;

namespace Eclipse.VRChatBench {
 [Serializable] public class Check {public string id;public bool passed;public string detail;}
 [Serializable] public class Verdict {
  public string task;public string variant;public string unityVersion;public string sdkVersion="3.10.5";public string scope="editor_asset_integration";public bool passed;public int checksPassed;public int checksTotal;public List<Check> checks=new List<Check>();
 }
 public static class Evaluator {
  const string Work="Assets/Work/";
  static void Test(Verdict r,string id,Func<bool> f,string detail) {
   try {r.checks.Add(new Check{id=id,passed=f(),detail=detail});}
   catch(Exception e){r.checks.Add(new Check{id=id,passed=false,detail=detail+" ("+e.GetType().Name+")"});}
  }
  static Transform Find(GameObject g,string path)=>g.transform.Find(path);
  static bool Near(Vector3 a,Vector3 b,float tolerance=.002f)=>(a-b).magnitude<=tolerance;
  static bool Single(GameObject g,string n)=>g.GetComponentsInChildren<Transform>(true).Count(t=>t.name==n)==1;
  static bool Renderable(Transform t){
   if(!t)return false;var r=t.GetComponent<MeshRenderer>();var m=t.GetComponent<MeshFilter>();
   return r&&m&&m.sharedMesh&&m.sharedMesh.vertexCount>0&&r.enabled&&r.sharedMaterial&&r.sharedMaterial.shader&&r.sharedMaterial.shader.name!="Hidden/InternalErrorShader";
  }
  static bool Common(GameObject g) {
   var d=g.GetComponent<VRCAvatarDescriptor>();var s=Find(g,"Skeleton");var h=Find(g,"Skeleton/Head");
   return g.activeSelf&&g.GetComponent<Animator>()&&d&&Near(d.ViewPosition,new Vector3(0,1.6f,0))&&s&&h&&
    Near(s.localScale,Vector3.one*.5f)&&Near(s.localPosition,Vector3.zero)&&Near(h.localPosition,new Vector3(0,3.2f,0))&&
    Near(h.localScale,Vector3.one*.75f)&&Quaternion.Angle(h.localRotation,Quaternion.Euler(0,30,0))<.5f&&
    Renderable(Find(g,"Skeleton/Body"))&&Renderable(Find(g,"Skeleton/Head/HeadShell"))&&
    Renderable(Find(g,"Badge"))&&Near(Find(g,"Badge").localPosition,new Vector3(.12f,1.15f,.2f))&&
    Find(g,"Badge").gameObject.activeSelf&&Single(g,"Badge")&&g.GetComponentsInChildren<Component>(true).All(c=>c!=null);
  }
  static GameObject Load(string name)=>AssetDatabase.LoadAssetAtPath<GameObject>(Work+name+".prefab");
  static VRCAvatarDescriptor Descriptor(GameObject g)=>g.GetComponent<VRCAvatarDescriptor>();
  static AnimatorController Controller(GameObject g) {
   var d=Descriptor(g);if(!d.customizeAnimationLayers)return null;
   var a=d.baseAnimationLayers.Where(l=>l.type==VRCAvatarDescriptor.AnimLayerType.FX&&!l.isDefault).ToArray();
   return a.Length==1?a[0].animatorController as AnimatorController:null;
  }
  static bool Params(GameObject g,params string[] names){
   var d=Descriptor(g);if(!d.customExpressions||!d.expressionParameters)return false;var p=d.expressionParameters.parameters;
   return p.Length==names.Length&&p.Select(x=>x.name).SequenceEqual(names)&&p.All(x=>x.valueType==VRCExpressionParameters.ValueType.Bool&&x.networkSynced&&x.defaultValue==(x.name=="Beacon"?1:0)&&x.saved==(x.name=="Beacon"));
  }
  static bool Menu(GameObject g,params string[] names) {
   var d=Descriptor(g);if(!d.customExpressions||!d.expressionsMenu)return false;var c=d.expressionsMenu.controls;
   return c.Count==names.Length&&c.Select(x=>x.name).SequenceEqual(names)&&c.Zip(names,(x,n)=>x.type==VRCExpressionsMenu.Control.ControlType.Toggle&&x.parameter!=null&&x.parameter.name==n&&Mathf.Approximately(x.value,1)).All(x=>x);
  }
  static AnimatorState State(AnimatorStateMachine sm,string name)=>sm.states.SingleOrDefault(x=>x.state.name==name).state;
  static bool Edge(AnimatorState from,AnimatorState to,string param,bool on) {
   if(from.transitions.Length!=1)return false;var t=from.transitions[0];if(t.destinationState!=to||t.hasExitTime||t.duration>.001f||t.conditions.Length!=1)return false;
   var c=t.conditions[0];return c.parameter==param&&c.mode==(on?AnimatorConditionMode.If:AnimatorConditionMode.IfNot);
  }
  static bool Binding(AnimationClip clip,string path,bool on) {
   if(!clip)return false;
   var b=AnimationUtility.GetCurveBindings(clip); if(b.Length!=1||AnimationUtility.GetObjectReferenceCurveBindings(clip).Length!=0)return false;
   if(b[0].type!=typeof(GameObject)||b[0].propertyName!="m_IsActive"||b[0].path!=path)return false;
   var c=AnimationUtility.GetEditorCurve(clip,b[0]);return c!=null&&c.length>0&&c.keys.All(k=>Mathf.Abs(k.value-(on?1:0))<.001f)&&Mathf.Abs(c.Evaluate(clip.length*.5f)-(on?1:0))<.001f;
  }
  static bool Graph(GameObject g,string name,bool def){
   var fx=Controller(g);if(!fx)return false;
   var p=fx.parameters.Where(x=>x.name==name).ToArray(); if(p.Length!=1||p[0].type!=AnimatorControllerParameterType.Bool||p[0].defaultBool!=def)return false;
   var l=fx.layers.Where(x=>x.name==name).ToArray();if(l.Length!=1||Mathf.Abs(l[0].defaultWeight-1)>.001f)return false;
   var sm=l[0].stateMachine;if(sm.states.Length!=2||sm.stateMachines.Length!=0||sm.anyStateTransitions.Length!=0||sm.entryTransitions.Length!=0)return false;
   var on=State(sm,"On");var off=State(sm,"Off");if(!on||!off||on.writeDefaultValues||off.writeDefaultValues||sm.defaultState!=(def?on:off))return false;
   string path="Skeleton/Head/"+name;
   return Edge(off,on,name,true)&&Edge(on,off,name,false)&&Binding(on.motion as AnimationClip,path,true)&&Binding(off.motion as AnimationClip,path,false);
  }
  static bool ExclusiveGraph(GameObject g,string second){
   var fx=Controller(g);
   return fx&&fx.layers.Length==2&&fx.parameters.Length==2&&fx.layers.Select(x=>x.name).SequenceEqual(new[]{"Beacon",second})&&fx.parameters.Select(x=>x.name).SequenceEqual(new[]{"Beacon",second});
  }
  static AnimationClip Clip(GameObject g,string name,bool on) {
   return State(Controller(g).layers.Single(x=>x.name==name).stateMachine,on?"On":"Off").motion as AnimationClip;
  }
  // Independent behavioral check: sample the actual serialized clips into an instantiated prefab.
  // This validates clip effects and isolation, not in-client VRChat playable-layer execution.
  static bool Sample(GameObject prefab,string second) {
   var g=(GameObject)PrefabUtility.InstantiatePrefab(prefab);
   try{
    var a=Find(g,"Skeleton/Head/Beacon").gameObject;var b=Find(g,"Skeleton/Head/"+second).gameObject;
    if(!a.activeSelf||b.activeSelf)return false;
    var badge=Find(g,"Badge").gameObject;
    var before=badge.transform.localPosition;
    var aOff=Clip(prefab,"Beacon",false);var aOn=Clip(prefab,"Beacon",true);
    var bOff=Clip(prefab,second,false);var bOn=Clip(prefab,second,true);
    aOff.SampleAnimation(g,.05f);if(a.activeSelf||b.activeSelf)return false;
    bOn.SampleAnimation(g,.05f);if(a.activeSelf||!b.activeSelf)return false;
    aOn.SampleAnimation(g,.05f);if(!a.activeSelf||!b.activeSelf)return false;
    bOff.SampleAnimation(g,.05f);if(!a.activeSelf||b.activeSelf)return false;
    return badge.activeSelf&&Near(before,badge.transform.localPosition);
   }finally{UnityEngine.Object.DestroyImmediate(g);}
  }
  static void Attach(Verdict v){
   var prefab=Load("Avatar");
   Test(v,"avatar-prefab",()=>prefab!=null,"Avatar.prefab imports");
   Test(v,"preserve-avatar",()=>Common(prefab),"Descriptor, skeleton, head orientation, body, badge, references preserved");
   Test(v,"unique-head-attachment",()=>Single(prefab,"EarTrim")&&Find(prefab,"Skeleton/Head/EarTrim")!=null,"Exactly one EarTrim directly under Head");
   Test(v,"renderable-accessory",()=>Renderable(Find(prefab,"Skeleton/Head/EarTrim"))&&Find(prefab,"Skeleton/Head/EarTrim").gameObject.activeSelf,"Renderable, active mesh and material");
   Test(v,"head-space-position",()=>{
    var g=(GameObject)PrefabUtility.InstantiatePrefab(prefab);try{var h=Find(g,"Skeleton/Head");var t=Find(g,"Skeleton/Head/EarTrim");return Near(t.position,h.position+h.up*.12f)&&Quaternion.Angle(t.rotation,h.rotation)<.5f;}finally{UnityEngine.Object.DestroyImmediate(g);}
   },"World-space offset 0.12 m along head up, aligned rotation");
   Test(v,"scale-compensation",()=>{
    var g=(GameObject)PrefabUtility.InstantiatePrefab(prefab);try{return Near(Find(g,"Skeleton/Head/EarTrim").lossyScale,new Vector3(.12f,.06f,.12f));}finally{UnityEngine.Object.DestroyImmediate(g);}
   },"Accessory world scale 0.12 × 0.06 × 0.12 m");
  }
  static void Expressions(Verdict v,GameObject g,string tag,string second){
   Test(v,tag+"preserve-avatar",()=>Common(g),"Descriptor, skeleton, geometry, badge and references preserved");
   Test(v,tag+"renderables",()=>Renderable(Find(g,"Skeleton/Head/Beacon"))&&Renderable(Find(g,"Skeleton/Head/"+second))&&Single(g,"Beacon")&&Single(g,second),"Two unique effect renderables remain");
   Test(v,tag+"parameter-schema",()=>Params(g,"Beacon",second),"Ordered, unique synced bools; Beacon on/saved, "+second+" off/not saved");
   Test(v,tag+"menu-wiring",()=>Menu(g,"Beacon",second),"Two ordered VRChat controls reference corresponding bools");
   Test(v,tag+"fx-beacon",()=>Graph(g,"Beacon",true),"Beacon state machine & exact active-state clip bindings preserved");
   Test(v,tag+"fx-"+second.ToLowerInvariant(),()=>Graph(g,second,false),"New state machine & exact active-state clip bindings");
   Test(v,tag+"no-conflicting-fx",()=>ExclusiveGraph(g,second),"Two independent FX parameters/layers; no conflicting extra layers");
   Test(v,tag+"clip-behavior",()=>Sample(g,second),"Sample actual clips: independently turn both off/on, preserve badge");
  }
  static bool ShaderProfile(GameObject g,string shader){
   var renderers=g.GetComponentsInChildren<MeshRenderer>(true);
   return renderers.Length==5&&renderers.All(r=>r.sharedMaterial&&r.sharedMaterial.shader&&r.sharedMaterial.shader.name==shader&&r.sharedMeshAvailable());
  }
  static bool sharedMeshAvailable(this MeshRenderer r)=>r.GetComponent<MeshFilter>()?.sharedMesh!=null;
  static bool ColorMatch(GameObject g){
   var mat=Find(g,"Skeleton/Head/Glow").GetComponent<MeshRenderer>().sharedMaterial;
   return mat.HasProperty("_Color")&&((Vector4)mat.GetColor("_Color")-(Vector4)Fixture.GlowColor).magnitude<.025f;
  }
  public static Verdict Score(string task,string variant){
   var v=new Verdict{task=task,variant=variant,unityVersion=Application.unityVersion};
   if(task==Fixture.Tasks[0])Attach(v);
   else if(task==Fixture.Tasks[1]){var g=Load("Avatar");Test(v,"avatar-prefab",()=>g!=null,"Avatar.prefab imports");Expressions(v,g,"","Spark");}
   else if(task==Fixture.Tasks[2]){
    var pc=Load("PC");var q=Load("Quest");
    Test(v,"two-prefabs",()=>pc&&q,"Separate PC and Quest prefabs import");
    Expressions(v,pc,"pc-","Glow");Expressions(v,q,"quest-","Glow");
    Test(v,"pc-shader",()=>ShaderProfile(pc,Fixture.PC),"PC profile retains Standard materials");
    Test(v,"quest-shader",()=>ShaderProfile(q,Fixture.Mobile),"All Quest renderables use pinned VRChat Mobile Toon Standard");
    Test(v,"glow-color-preserved",()=>ColorMatch(pc)&&ColorMatch(q),"Glow accent color preserved");
    Test(v,"cross-profile-parameter-parity",()=>{
     var a=Descriptor(pc).expressionParameters.parameters;var b=Descriptor(q).expressionParameters.parameters;
     return a.Length==b.Length&&a.Zip(b,(x,y)=>x.name==y.name&&x.valueType==y.valueType&&x.networkSynced==y.networkSynced&&x.saved==y.saved&&x.defaultValue==y.defaultValue).All(z=>z);
    },"Parameter order/type/default/sync/saved parity");
   }else throw new ArgumentException("Unknown task");
   v.checksPassed=v.checks.Count(c=>c.passed);v.checksTotal=v.checks.Count;v.passed=v.checksPassed==v.checksTotal;
   return v;
  }
 }
}
