#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_err_fun(double *nom_x, double *delta_x, double *out_6497612007031226454);
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_520175780762341028);
void pose_H_mod_fun(double *state, double *out_7184773497325296525);
void pose_f_fun(double *state, double dt, double *out_2766655883216943986);
void pose_F_fun(double *state, double dt, double *out_697776783210423895);
void pose_h_4(double *state, double *unused, double *out_1876483272416762279);
void pose_H_4(double *state, double *unused, double *out_7987748497593305838);
void pose_h_10(double *state, double *unused, double *out_7754487980486677888);
void pose_H_10(double *state, double *unused, double *out_7105941813732070269);
void pose_h_13(double *state, double *unused, double *out_1707365773633088351);
void pose_H_13(double *state, double *unused, double *out_7246721750783912977);
void pose_h_14(double *state, double *unused, double *out_7275573614946546347);
void pose_H_14(double *state, double *unused, double *out_6495754719776761249);
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt);
}