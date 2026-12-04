import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';
import { RouterModule, Router } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';
import { ProfileFacade } from '../../facades/-profile.facade';
import { AuthService } from '../../services/auth';
import { take } from 'rxjs/operators';

@Component({
  standalone: true,
  selector: 'app--profile-edit-page',
  imports: [CommonModule, ReactiveFormsModule, RouterModule, TranslateModule],
  templateUrl: './-profile-edit.page.html'
})
export class ProfileEditPage implements OnInit {
  loading$ = this.facade.loading$;
  error$ = this.facade.error$;
  profile$ = this.facade.profile$;

  form = this.fb.group({
    email: ['', [Validators.required, Validators.email]],
    nom: ['', [Validators.required, Validators.minLength(2)]],
    prenom: ['', [Validators.required, Validators.minLength(2)]]
  });

  private Id!: number;

  constructor(
    private fb: FormBuilder,
    private facade: ProfileFacade,
    private router: Router,
    private authService: AuthService
  ) {}

  ngOnInit(): void {
    const id = this.authService.getUserId();
    if (!id) {
      this.router.navigate(['/login']);
      return;
    }

    this.Id = id;

    this.facade.loadProfile(this.Id);

    this.profile$.pipe(take(1)).subscribe((p) => {
      if (!p) return;

      this.form.patchValue({
        email: p.email,
        nom: p.nom,
        prenom: p.prenom
      });
    });
  }

  save(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.facade.updateProfile(this.Id, this.form.value, () => {
      this.router.navigate(['/-profile']);
    });
  }

  cancel(): void {
    this.router.navigate(['/-profile']);
  }
}