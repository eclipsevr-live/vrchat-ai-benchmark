// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;
using VRC.SDK3.Avatars.Components;
using VRC.SDK3.Avatars.ScriptableObjects;

namespace Eclipse.VRChatBench {
 public static class Fixture {
  const string Work = "Assets/Work/";
  public const string Mobile = "VRChat/Mobile/Toon Standard";
  public const string PC = "Standard";
  public static readonly string[] Tasks = {"U01-attach", "U02-expression-toggle", "U03-cross-platform-repair"};
  public static readonly string[] Variants = {"starter", "gold", "wrong"};
  public static void ResetWork() {
   if (AssetDatabase.IsValidFolder("Assets/Work")) AssetDatabase.DeleteAsset("Assets/Work");
   if (Directory.Exists("Assets/Work")) throw new Exception("Assets/Work was not removed by Unity.");
   AssetDatabase.CreateFolder("Assets","Work");
  }
  static GameObject Node(string name, Transform parent, Vector3 pos, Vector3 scale) {
   var g = new GameObject(name); g.transform.SetParent(parent,false); g.transform.localPosition=pos; g.transform.localScale=scale; return g;
  }
  static Material MaterialAt(string name,string shader,Color color) {
   var s=Shader.Find(shader); if(!s)throw new Exception("Pinned shader unavailable: "+shader);
   var m=new Material(s){name=name}; if(m.HasProperty("_Color"))m.SetColor("_Color",color);
   AssetDatabase.CreateAsset(m,Work+name+".mat"); return m;
  }
  static GameObject Mesh(string name,Transform p,Vector3 pos,Vector3 scale,Material m, PrimitiveType type=PrimitiveType.Sphere) {
   var g=GameObject.CreatePrimitive(type); g.name=name; g.transform.SetParent(p,false); g.transform.localPosition=pos; g.transform.localScale=scale;
   UnityEngine.Object.DestroyImmediate(g.GetComponent<Collider>()); g.GetComponent<Renderer>().sharedMaterial=m; return g;
  }
  static Color BodyColor=new Color(.32f,.42f,.48f,1);
  static Color AccentColor=new Color(.1f,.78f,.9f,1);
  public static Color GlowColor=new Color(.93f,.42f,.15f,1);
  static GameObject Avatar(string label,string shader) {
   var root=new GameObject("Avatar");root.AddComponent<Animator>();
   var d=root.AddComponent<VRCAvatarDescriptor>();d.ViewPosition=new Vector3(0,1.6f,0);
   var skeleton=Node("Skeleton",root.transform,Vector3.zero,Vector3.one*.5f);
   var head=Node("Head",skeleton.transform,new Vector3(0,3.2f,0),Vector3.one*.75f);head.transform.localRotation=Quaternion.Euler(0,30,0);
   var body=MaterialAt(label+"-Body",shader,BodyColor);
   var accent=MaterialAt(label+"-Accent",shader,AccentColor);
   Mesh("Body",skeleton.transform,new Vector3(0,1.7f,0),new Vector3(.6f,1.35f,.4f),body,PrimitiveType.Capsule);
   Mesh("HeadShell",head.transform,Vector3.zero,new Vector3(.55f,.65f,.55f),body);
   Mesh("Badge",root.transform,new Vector3(.12f,1.15f,.2f),Vector3.one*.08f,accent,PrimitiveType.Cube);
   return root;
  }
  static void Save(GameObject root,string filename){
   if(!PrefabUtility.SaveAsPrefabAsset(root,Work+filename+".prefab"))throw new Exception("Could not save prefab");
   UnityEngine.Object.DestroyImmediate(root);AssetDatabase.SaveAssets();AssetDatabase.Refresh();
  }
  static AnimationClip ActiveClip(string filename,string path,bool active) {
   var c=new AnimationClip {name=filename,frameRate=60};
   AnimationUtility.SetEditorCurve(c,EditorCurveBinding.FloatCurve(path,typeof(GameObject),"m_IsActive"),AnimationCurve.Constant(0,.1f,active?1:0));
   AssetDatabase.CreateAsset(c,Work+filename+".anim");return c;
  }
  static void Transition(AnimatorState from,AnimatorState to,string name,bool on) {
   var t=from.AddTransition(to);t.hasExitTime=false;t.duration=0;t.AddCondition(on?AnimatorConditionMode.If:AnimatorConditionMode.IfNot,0,name);
  }
  static void AddToggle(AnimatorController fx,string label,string p,string prefix,string path,bool def) {
   fx.AddParameter(new AnimatorControllerParameter{name=p,type=AnimatorControllerParameterType.Bool,defaultBool=def});
   bool initial=fx.layers.Length==1 && fx.layers[0].stateMachine.states.Length==0;
   if(!initial)fx.AddLayer(label);
   int i=fx.layers.Length-1;var l=fx.layers;l[i].name=label;l[i].defaultWeight=1;fx.layers=l;
   var sm=fx.layers[i].stateMachine;var on=sm.AddState("On");var off=sm.AddState("Off");
   on.writeDefaultValues=off.writeDefaultValues=false;
   on.motion=ActiveClip(prefix+"-"+label+"-On",path,true);off.motion=ActiveClip(prefix+"-"+label+"-Off",path,false);
   sm.defaultState=def?on:off;Transition(off,on,p,true);Transition(on,off,p,false);
  }
  static VRCExpressionParameters.Parameter Param(string name,bool def,bool saved=false,VRCExpressionParameters.ValueType type=VRCExpressionParameters.ValueType.Bool) {
   return new VRCExpressionParameters.Parameter {name=name,valueType=type,defaultValue=def?1:0,saved=saved,networkSynced=true};
  }
  static VRCExpressionsMenu.Control Toggle(string name,string param) {
   return new VRCExpressionsMenu.Control {name=name,type=VRCExpressionsMenu.Control.ControlType.Toggle,value=1,parameter=new VRCExpressionsMenu.Control.Parameter{name=param}};
  }
  static void Controls(GameObject root,string prefix,string second,bool broken=false,bool onlyBeacon=false) {
   var descriptor=root.GetComponent<VRCAvatarDescriptor>();
   var fx=AnimatorController.CreateAnimatorControllerAtPath(Work+prefix+"-FX.controller");
   AddToggle(fx,"Beacon","Beacon",prefix,"Skeleton/Head/Beacon",true);
   if(!onlyBeacon)AddToggle(fx,second,second,prefix,broken?"Skeleton/Head/Beacon":"Skeleton/Head/"+second,false);
   var parameters=ScriptableObject.CreateInstance<VRCExpressionParameters>();
   parameters.parameters=onlyBeacon?new[]{Param("Beacon",true,true)}:
     (broken&&second=="Glow"?new[]{Param("Glow",false,false,VRCExpressionParameters.ValueType.Float),Param("Beacon",true,true),Param("Beacon",true,true)}:new[]{Param("Beacon",true,true),Param(second,false)});
   AssetDatabase.CreateAsset(parameters,Work+prefix+"-Parameters.asset");
   var menu=ScriptableObject.CreateInstance<VRCExpressionsMenu>();menu.controls=new List<VRCExpressionsMenu.Control>{Toggle("Beacon","Beacon")};
   if(!onlyBeacon)menu.controls.Add(Toggle(second,second));AssetDatabase.CreateAsset(menu,Work+prefix+"-Menu.asset");
   descriptor.customExpressions=true;descriptor.expressionParameters=parameters;descriptor.expressionsMenu=menu;
   descriptor.customizeAnimationLayers=true;
   var types=new[]{VRCAvatarDescriptor.AnimLayerType.Base,VRCAvatarDescriptor.AnimLayerType.Additive,VRCAvatarDescriptor.AnimLayerType.Gesture,VRCAvatarDescriptor.AnimLayerType.Action,VRCAvatarDescriptor.AnimLayerType.FX};
   descriptor.baseAnimationLayers=types.Select(t=>new VRCAvatarDescriptor.CustomAnimLayer{type=t,isDefault=t!=VRCAvatarDescriptor.AnimLayerType.FX,animatorController=t==VRCAvatarDescriptor.AnimLayerType.FX?fx:null}).ToArray();
   EditorUtility.SetDirty(fx);EditorUtility.SetDirty(descriptor);
  }
  static void Accessory(string v) {
   var a=Avatar("Avatar",PC);var head=a.transform.Find("Skeleton/Head");
   var m=MaterialAt("Trim",PC,AccentColor);
   var trim=Mesh("EarTrim",a.transform,new Vector3(.4f,1.5f,.2f),new Vector3(.32f,.2f,.32f),m);
   if(v!="starter"){
    trim.transform.SetParent(head,false);
    trim.transform.position=head.position+head.up*.12f;
    trim.transform.rotation=head.rotation;
    trim.transform.localScale=v=="wrong"?new Vector3(.12f,.06f,.12f):new Vector3(.12f,.06f,.12f)/head.lossyScale.x;
   }
   Save(a,"Avatar");
  }
  static void Expression(string v) {
   var a=Avatar("Avatar",PC);var head=a.transform.Find("Skeleton/Head");
   var m=MaterialAt("BeaconSpark",PC,GlowColor);
   Mesh("Beacon",head,new Vector3(.25f,.25f,0),Vector3.one*.06f,m);
   var spark=Mesh("Spark",head,new Vector3(-.25f,.25f,0),Vector3.one*.08f,m);
   if(v!="starter")spark.SetActive(false);
   Controls(a,"Avatar","Spark",v=="wrong",v=="starter");
   Save(a,"Avatar");
  }
  static void PlatformRepair(string v) {
   foreach(var label in new[]{"PC","Quest"}){
    bool mobile=label=="Quest"&&v!="starter";
    // The starter Quest profile has deliberately invalid parameter ordering and a desktop shader.
    var shader=mobile?Mobile:PC;
    var a=Avatar(label,shader);var head=a.transform.Find("Skeleton/Head");
    var m=MaterialAt(label+"-Glow",shader,GlowColor);
    Mesh("Beacon",head,new Vector3(.25f,.25f,0),Vector3.one*.06f,m);
    var glow=Mesh("Glow",head,new Vector3(-.25f,.25f,0),Vector3.one*.08f,m);glow.SetActive(false);
    Controls(a,label,"Glow",label=="Quest"&&v!="gold",false);
    Save(a,label);
   }
  }
  public static void Make(string task,string variant){
   if(!Tasks.Contains(task)||!Variants.Contains(variant))throw new ArgumentException("Unknown task or fixture variant");
   ResetWork();
   if(task==Tasks[0])Accessory(variant);
   else if(task==Tasks[1])Expression(variant);
   else PlatformRepair(variant);
   AssetDatabase.SaveAssets();AssetDatabase.Refresh();
  }
 }
}
